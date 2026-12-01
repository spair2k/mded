"""Modal screens: contents, flavour picker, help."""

from __future__ import annotations

from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import OptionList, Static
from textual.widgets.option_list import Option

from mded.flavors import FLAVORS, Flavor
from mded.render import Heading
from mded.theme import Palette


class _Dialog(ModalScreen):
    BINDINGS = [
        Binding("escape", "close_dialog", "Close", show=False),
        Binding("q", "close_dialog", "Close", show=False),
    ]

    def action_close_dialog(self) -> None:
        self.dismiss(None)


class TocScreen(_Dialog):
    """A minimal table of contents."""

    def __init__(self, headings: list[Heading], palette: Palette, title: str = "Contents") -> None:
        super().__init__()
        self.headings = headings
        self.palette = palette
        self.dialog_title = title

    def compose(self) -> ComposeResult:
        yield Vertical(
            Static(self.dialog_title, id="dialog-title", markup=False),
            OptionList(id="dialog-list", markup=False, compact=True),
            Static("enter jump   esc close", classes="dialog-hint"),
            id="dialog",
            classes="md-dialog",
        )

    def on_mount(self) -> None:
        options = self.query_one("#dialog-list", OptionList)
        for index, heading in enumerate(self.headings):
            indent = "  " * max(0, min(heading.level - 1, 4))
            style = self.palette.heading if heading.level <= 2 else self.palette.dim
            prompt = Text()
            prompt.append(indent)
            prompt.append(_shorten(heading.text, 68), style="bold" if heading.level <= 2 else "")
            prompt.stylize(style)
            options.add_option(Option(prompt, id=str(index)))
        options.focus()
        options.highlighted = 0

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        self.dismiss(event.option_index)


class FlavorScreen(_Dialog):
    """Pick the Markdown dialect."""

    def __init__(self, current: Flavor) -> None:
        super().__init__()
        self.current = current

    def compose(self) -> ComposeResult:
        yield Vertical(
            Static("Markdown flavour", id="dialog-title"),
            OptionList(id="dialog-list", markup=False, compact=True),
            Static("enter apply   esc close", classes="dialog-hint"),
            id="dialog",
            classes="md-dialog",
        )

    def on_mount(self) -> None:
        options = self.query_one("#dialog-list", OptionList)
        current_index = 0
        for index, flavor in enumerate(FLAVORS.values()):
            prompt = Text()
            if flavor.id == self.current.id:
                current_index = index
                prompt.append("● ", style="bold")
            else:
                prompt.append("  ")
            prompt.append(flavor.name, style="bold")
            prompt.append("  ")
            prompt.append(" · ".join(flavor.features), style="dim")
            options.add_option(Option(prompt, id=flavor.id))
        options.focus()
        options.highlighted = current_index

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        self.dismiss(str(event.option.id))


class HelpScreen(_Dialog):
    """Keyboard reference and notes on the current phase."""

    def __init__(self, palette: Palette, version: str) -> None:
        super().__init__()
        self.palette = palette
        self.version = version

    def compose(self) -> ComposeResult:
        yield Vertical(
            Static("Help", id="dialog-title"),
            VerticalScroll(
                Static(_help_text(self.palette, self.version), id="help-body", markup=False),
                id="help-scroll",
                can_focus=True,
            ),
            Static("esc close", classes="dialog-hint"),
            id="dialog",
            classes="md-dialog md-dialog-wide",
        )

    def on_mount(self) -> None:
        self.query_one("#help-scroll", VerticalScroll).focus()


def _help_text(palette: Palette, version: str) -> Text:
    text = Text()
    text.append("mded", style=f"bold {palette.heading}")
    text.append(f" · {version}\n", style=palette.dim)
    text.append("A quiet Markdown viewer for the terminal.\n\n", style=palette.dim)

    first = True

    def section(title: str) -> None:
        nonlocal first
        if not first:
            text.append("\n")
        first = False
        text.append(f"{title}\n", style=f"bold {palette.mark}")

    def row(keys: str, description: str) -> None:
        text.append(f"  {keys:<18}", style=palette.accent)
        text.append(f"{description}\n", style=palette.foreground)

    section("Navigation")
    row("↑ ↓ / j k", "scroll one line")
    row("space / b", "page down / up")
    row("g / G", "jump to top / bottom")
    row("wheel", "scroll with the mouse")

    section("View")
    row("f", "cycle Markdown flavour")
    row("shift+f", "choose a flavour")
    row("t", "table of contents")
    row("w", "readable / full width")
    row("c", "switch theme")
    row("r", "reload from disk")

    section("Files")
    row("[ / ]", "previous / next file")
    row("q", "quit")

    text.append("\nPhase 1 ", style=f"bold {palette.mark}")
    text.append(
        "is a read-only renderer. Phase 2 adds a split editor with live preview.\n\n",
        style=palette.foreground,
    )

    section("Flavours")
    for flavor in FLAVORS.values():
        text.append(f"  {flavor.name:<16}", style=palette.foreground)
        text.append(f"{flavor.summary}\n", style=palette.dim)
    return text


def _shorten(value: str, limit: int) -> str:
    return value if len(value) <= limit else value[: limit - 1] + "…"


__all__ = ["TocScreen", "FlavorScreen", "HelpScreen"]
