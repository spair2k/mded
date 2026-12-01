"""Render parsed Markdown into a tree of Textual widgets."""

from __future__ import annotations

from dataclasses import dataclass, field

from pygments.util import ClassNotFound
from rich.box import SIMPLE_HEAD
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text
from textual.containers import Horizontal, Vertical
from textual.widget import Widget
from textual.widgets import Rule, Static

from mded.flavors import Flavor
from mded.inline import InlineRenderer
from mded.model import Node, build_tree, plain_text
from mded.theme import Palette, syntax_theme


@dataclass
class Heading:
    level: int
    text: str
    widget: Static


@dataclass
class RenderedDocument:
    widgets: list[Widget] = field(default_factory=list)
    headings: list[Heading] = field(default_factory=list)
    title: str | None = None


class MarkdownRenderer:
    """Walk a token tree and build widgets with a quiet, readable style."""

    def __init__(self, palette: Palette) -> None:
        self.palette = palette
        self.inline = InlineRenderer(palette)
        self.result = RenderedDocument()
        self._quote_depth = 0

    def render(self, source: str, flavor: Flavor) -> RenderedDocument:
        self.result = RenderedDocument()
        root = build_tree(flavor.parse(source))
        self.result.widgets = self._blocks(root)
        return self.result

    # -- block level -------------------------------------------------

    def _blocks(self, node: Node) -> list[Widget]:
        widgets: list[Widget] = []
        for child in node.children:
            widget = self._block(child)
            if widget is not None:
                widgets.append(widget)
        return widgets

    def _block(self, node: Node) -> Widget | None:
        token_type = node.type

        if token_type == "heading_open":
            return self._heading(node)
        if token_type == "paragraph_open":
            return self._paragraph(node)
        if token_type in ("fence", "code_block"):
            return self._code(node)
        if token_type == "bullet_list_open":
            return self._list(node, ordered=False)
        if token_type == "ordered_list_open":
            return self._list(node, ordered=True)
        if token_type == "blockquote_open":
            self._quote_depth += 1
            try:
                children = self._blocks(node)
            finally:
                self._quote_depth -= 1
            if children:
                children[-1].add_class("md-quote-last")
            return Vertical(*children, classes="md-quote")
        if token_type == "hr":
            return Rule(classes="md-rule")
        if token_type == "table_open":
            return self._table(node)
        if token_type == "front_matter":
            return self._front_matter(node.token.content)
        if token_type == "html_block":
            return Static(
                Text(node.token.content.rstrip(), style=self.palette.dim),
                classes="md-html",
                markup=False,
            )
        if token_type == "dl_open":
            return self._definition_list(node)
        if token_type == "footnote_block_open":
            return self._footnotes(node)
        return None

    def _heading(self, node: Node) -> Widget | None:
        inline = node.find("inline")
        if inline is None:
            return None
        level = int(node.token.tag.lstrip("h") or 1)
        text = self.inline.render(inline, self._inline_color())
        label = plain_text(inline)
        widget = Static(text, classes=f"md-heading md-h{level}", markup=False)
        self.result.headings.append(Heading(level=level, text=label or "—", widget=widget))
        if self.result.title is None and level == 1 and label:
            self.result.title = label
        return widget

    def _paragraph(self, node: Node) -> Widget | None:
        inline = node.find("inline")
        if inline is None:
            return None
        text = self.inline.render(inline, self._inline_color())
        if not text.plain.strip():
            return None
        return Static(text, classes="md-paragraph", markup=False)

    def _inline_color(self) -> str | None:
        return self.palette.quote if self._quote_depth else None

    def _code(self, node: Node) -> Widget:
        code = node.token.content.rstrip("\n")
        info = (node.token.info or "").strip().split()
        language = info[0] if info else ""
        if language:
            try:
                return Static(
                    Syntax(
                        code,
                        language,
                        theme=syntax_theme(self.palette),
                        background_color=self.palette.code_bg,
                        word_wrap=True,
                        padding=0,
                    ),
                    classes="md-code",
                    markup=False,
                )
            except ClassNotFound:
                pass
        text = Text(code, style=f"{self.palette.code_fg} on {self.palette.code_bg}")
        return Static(text, classes="md-code", markup=False)

    def _list(self, node: Node, ordered: bool) -> Widget:
        token = node.token
        try:
            number = int(token.attrGet("start") or 1)
        except (TypeError, ValueError):
            number = 1
        rows: list[Widget] = []
        for item in node.find_all("list_item_open"):
            marker, marker_style = self._list_marker(item, ordered, number)
            if ordered and "task-list-item" not in item.attr_class:
                number += 1
            content = Vertical(*self._blocks(item), classes="md-list-content")
            row = Horizontal(
                Static(Text(marker, style=marker_style), classes="md-list-marker", markup=False),
                content,
                classes="md-list-row",
            )
            rows.append(row)
        classes = "md-list md-list-ordered" if ordered else "md-list"
        return Vertical(*rows, classes=classes)

    def _list_marker(self, item: Node, ordered: bool, number: int) -> tuple[str, str]:
        if "task-list-item" in item.attr_class:
            checked = self._task_checked(item)
            return ("☑" if checked else "☐"), self.palette.mark
        if ordered:
            return f"{number}.", self.palette.mark
        return "•", self.palette.mark

    @staticmethod
    def _task_checked(item: Node) -> bool:
        for paragraph in item.children:
            for inline in paragraph.children:
                for token_node in inline.children:
                    if token_node.type != "html_inline":
                        continue
                    if "task-list-item-checkbox" in token_node.token.content:
                        return "checked" in token_node.token.content
        return False

    def _definition_list(self, node: Node) -> Widget:
        children: list[Widget] = []
        for child in node.children:
            if child.type == "dt_open":
                inline = child.find("inline")
                if inline is not None:
                    text = self.inline.render(inline)
                    text.stylize("bold")
                    children.append(Static(text, classes="md-dt", markup=False))
            elif child.type == "dd_open":
                children.append(Vertical(*self._blocks(child), classes="md-dd"))
        return Vertical(*children, classes="md-dl")

    def _table(self, node: Node) -> Widget:
        table = Table(
            box=SIMPLE_HEAD,
            show_edge=False,
            pad_edge=False,
            padding=(0, 2),
            border_style=self.palette.rule,
            header_style=f"bold {self.palette.heading}",
            expand=False,
        )
        head = node.find("thead_open")
        body = node.find("tbody_open")

        columns_added = False
        if head is not None:
            for row in head.find_all("tr_open"):
                cells = self._table_cells(row)
                if not cells:
                    continue
                for cell, align in cells:
                    table.add_column(cell, justify=align, no_wrap=False)
                columns_added = True
                break

        rows_root = body if body is not None else node
        body_rows = rows_root.find_all("tr_open")
        width = max((len(self._table_cells(row)) for row in body_rows), default=0)
        if not columns_added:
            for _ in range(width):
                table.add_column("", justify="left")
        for row in body_rows:
            cells = self._table_cells(row)
            if not cells:
                continue
            table.add_row(*[cell for cell, _ in cells])

        return Static(table, classes="md-table", markup=False)

    def _table_cells(self, row: Node) -> list[tuple[Text, str]]:
        cells: list[tuple[Text, str]] = []
        for cell in row.children:
            if cell.type not in ("th_open", "td_open"):
                continue
            inline = cell.find("inline")
            text = self.inline.render(inline) if inline is not None else Text()
            align = _cell_alignment(cell)
            cells.append((text, align))
        return cells

    def _front_matter(self, content: str) -> Widget:
        text = Text()
        for index, line in enumerate(content.splitlines()):
            key, separator, value = line.partition(":")
            if index:
                text.append("\n")
            if separator:
                text.append(key.strip(), style=f"bold {self.palette.dim}")
                text.append("  ", style=self.palette.dim)
                text.append(value.strip(), style=self.palette.foreground)
            else:
                text.append(line, style=self.palette.dim)
        return Static(text, classes="md-meta", markup=False)

    def _footnotes(self, node: Node) -> Widget:
        rows: list[Widget] = []
        for note in node.find_all("footnote_open"):
            note_id = note.token.attrGet("id")
            try:
                marker = f"[{int(note_id) + 1}]"
            except (TypeError, ValueError):
                marker = "[*]"
            content = Vertical(*self._blocks(note), classes="md-fn-content")
            marker_widget = Static(
                Text(marker, style=self.palette.mark),
                classes="md-fn-marker",
                markup=False,
            )
            rows.append(
                Horizontal(
                    marker_widget,
                    content,
                    classes="md-fn-row",
                )
            )
        return Vertical(Rule(classes="md-fn-rule"), *rows, classes="md-footnotes")

    # -- helpers -----------------------------------------------------


def _cell_alignment(cell: Node) -> str:
    style = str(cell.token.attrGet("style") or "")
    if "text-align:right" in style:
        return "right"
    if "text-align:center" in style:
        return "center"
    return "left"


def render_markdown(source: str, flavor: Flavor, palette: Palette) -> RenderedDocument:
    return MarkdownRenderer(palette).render(source, flavor)


__all__ = ["Heading", "RenderedDocument", "MarkdownRenderer", "render_markdown"]
