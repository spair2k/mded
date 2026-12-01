"""Convert inline markdown tokens into a Rich ``Text`` object."""

from __future__ import annotations

from pathlib import Path

from rich.style import Style
from rich.text import Text

from mded.model import Node
from mded.theme import Palette

_TASK_CHECKBOX = 'class="task-list-item-checkbox"'


class InlineRenderer:
    """Render emphasis, links, inline code, images and footnotes."""

    def __init__(self, palette: Palette) -> None:
        self.palette = palette

    def render(self, node: Node, color: str | None = None) -> Text:
        """Render an inline node; ``color`` is the surrounding block's colour.

        Inline markup (emphasis, images, HTML) inherits it so a blockquote can
        restyle its text without losing bold/italic.
        """
        text = Text()
        self._walk(node, text, {"color": color} if color else {})
        return text

    def _walk(self, node: Node, text: Text, style: dict) -> None:
        for child in node.children:
            token = child.token
            token_type = token.type

            if token_type == "text":
                text.append(token.content, self._style(style))
            elif token_type == "code_inline":
                code_style = {
                    "color": self.palette.code_fg,
                    "bgcolor": self.palette.code_bg,
                }
                merged = {**style, **code_style}
                text.append(" ", self._style(merged))
                text.append(token.content, self._style(merged))
                text.append(" ", self._style(merged))
            elif token_type == "softbreak":
                text.append(" ", self._style(style))
            elif token_type == "hardbreak":
                text.append("\n", self._style(style))
            elif token_type == "image":
                self._image(child, text, style)
            elif token_type == "html_inline":
                self._html_inline(token.content, text, style)
            elif token_type == "footnote_ref":
                meta = token.meta or {}
                number = meta.get("id", token.attrGet("id"))
                try:
                    label = str(int(number) + 1)
                except (TypeError, ValueError):
                    label = str(meta.get("label", "?"))
                text.append(f"[{label}]", self._style({**style, "color": self.palette.accent}))
            elif token_type == "footnote_anchor":
                continue
            elif token_type == "link_open":
                href = token.attrGet("href") or ""
                self._walk(
                    child,
                    text,
                    {
                        **style,
                        "color": self.palette.accent,
                        "underline": True,
                        "link": str(href),
                    },
                )
            elif token.nesting == 1 and token_type in _INLINE_STYLES:
                self._walk(child, text, {**style, **_INLINE_STYLES[token_type](self.palette)})
            elif token.children:
                self._walk(child, text, style)

    def _image(self, node: Node, text: Text, style: dict) -> None:
        alt = node.token.content.strip()
        source = str(node.token.attrGet("src") or "")
        label = alt or Path(source).name or "image"
        text.append(" ", self._style(style))
        text.append("▧ ", self._style({**style, "color": self.palette.mark}))
        label_color = style.get("color", self.palette.foreground)
        text.append(label, self._style({**style, "color": label_color}))

    def _html_inline(self, content: str, text: Text, style: dict) -> None:
        lowered = content.lower()
        if "task-list-item-checkbox" in content:
            # Checkbox markers are rendered by the list renderer instead.
            return
        if lowered in ("<br>", "<br/>", "<br />"):
            text.append("\n", self._style(style))
            return
        text.append(content, self._style({**style, "color": self.palette.dim}))

    @staticmethod
    def _style(style: dict) -> Style:
        return Style(**style)


def _emphasis(palette: Palette) -> dict:
    return {"italic": True}


def _strong(palette: Palette) -> dict:
    return {"bold": True}


def _strike(palette: Palette) -> dict:
    return {"strike": True}


_INLINE_STYLES = {
    "em_open": _emphasis,
    "strong_open": _strong,
    "s_open": _strike,
}


__all__ = ["InlineRenderer"]
