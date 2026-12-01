"""Reusable widgets for the viewer."""

from __future__ import annotations

from rich.text import Text
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.message import Message
from textual.timer import Timer
from textual.widgets import Static

from mded.theme import Palette


class DocumentView(VerticalScroll):
    """Scrollable page with a quiet scrollbar and a readable column."""

    can_focus = True

    class Progress(Message):
        """Posted whenever the scroll position changes."""

        def __init__(self, percent: int) -> None:
            self.percent = percent
            super().__init__()

    def __init__(self) -> None:
        super().__init__(id="scroller")

    def compose(self):
        yield Vertical(id="page")

    @property
    def page(self) -> Vertical:
        return self.query_one("#page", Vertical)

    def scroll_fraction(self) -> float:
        maximum = self.max_scroll_y
        if maximum <= 0:
            return 0.0
        return min(1.0, max(0.0, self.scroll_y / maximum))

    def restore_fraction(self, fraction: float) -> None:
        maximum = self.max_scroll_y
        if maximum > 0:
            self.scroll_y = round(maximum * min(1.0, max(0.0, fraction)))

    def watch_scroll_y(self, old_value: float, new_value: float) -> None:
        self._post_progress()

    def on_resize(self) -> None:
        self._post_progress()

    def _post_progress(self) -> None:
        maximum = self.max_scroll_y
        percent = 100 if maximum <= 0 else round(self.scroll_y / maximum * 100)
        self.post_message(self.Progress(int(percent)))


class StatusBar(Horizontal):
    """One-line status: identity, file, dialect, position, and hints."""

    FULL_HINTS = (
        "[@click=app.help]? help[/]  ·  "
        "[@click=app.pick_flavor]f flavour[/]  ·  "
        "[@click=app.contents]t contents[/]  ·  "
        "[@click=app.quit]q quit[/]"
    )
    COMPACT_HINTS = (
        "[@click=app.help]?[/]  ·  "
        "[@click=app.pick_flavor]f[/]  ·  "
        "[@click=app.contents]t[/]  ·  "
        "[@click=app.quit]q[/]"
    )
    DEFAULT_HINTS = FULL_HINTS

    def __init__(self) -> None:
        super().__init__()
        self._timer: Timer | None = None
        self._flashing = False

    def compose(self):
        yield Static("", id="status-main", markup=False)
        yield Static(self.FULL_HINTS, id="status-hints")

    def update_status(
        self,
        file_label: str,
        flavor_name: str,
        palette: Palette,
        percent: int,
    ) -> None:
        width = self.app.size.width
        hints, reserved = self._hints_for(width)
        label_limit = max(8, min(34, width - 27 - reserved - len(flavor_name)))
        label = _shorten(file_label, label_limit)
        text = Text()
        text.append("mded", style=f"bold {palette.accent}")
        text.append("  ·  ", style=palette.dim)
        text.append(label, style=palette.foreground)
        text.append("  ·  ", style=palette.dim)
        text.append(flavor_name, style=palette.dim)
        text.append("  ·  ", style=palette.dim)
        text.append(f"{percent:>3}%", style=palette.dim)
        self.query_one("#status-main", Static).update(text)
        if not self._flashing:
            self.query_one("#status-hints", Static).update(hints)

    def flash(self, message: str, palette: Palette, seconds: float = 2.5) -> None:
        hints = self.query_one("#status-hints", Static)
        self._flashing = True
        hints.update(Text(message, style=palette.mark))
        if self._timer is not None:
            self._timer.stop()
        self._timer = self.set_timer(seconds, self._clear_flash)

    def _clear_flash(self) -> None:
        self._timer = None
        self._flashing = False
        hints, _ = self._hints_for(self.app.size.width)
        self.query_one("#status-hints", Static).update(hints)

    def _hints_for(self, width: int) -> tuple[str, int]:
        if width >= 108:
            return self.FULL_HINTS, 46
        if width >= 72:
            return self.COMPACT_HINTS, 19
        return "", 0

    def on_resize(self) -> None:
        if self.is_mounted and not self._flashing:
            hints, _ = self._hints_for(self.app.size.width)
            self.query_one("#status-hints", Static).update(hints)


def _shorten(value: str, limit: int) -> str:
    return value if len(value) <= limit else value[: limit - 1] + "…"


__all__ = ["DocumentView", "StatusBar"]
