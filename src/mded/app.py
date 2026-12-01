"""The mded Textual application."""

from __future__ import annotations

from pathlib import Path

from textual.app import App, ComposeResult
from textual.binding import Binding

from mded import __version__
from mded.flavors import DEFAULT_FLAVOR, FLAVORS, Flavor, get_flavor
from mded.render import Heading, render_markdown
from mded.screens import FlavorScreen, HelpScreen, TocScreen
from mded.theme import DEFAULT_PALETTE, PALETTES
from mded.widgets import DocumentView, StatusBar


class MdedApp(App):
    """A minimalist, read-only Markdown viewer (phase 1)."""

    CSS_PATH = "styles/app.tcss"
    TITLE = "mded"

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("f", "cycle_flavor", "Flavour"),
        Binding("shift+f", "pick_flavor", "Flavour…"),
        Binding("t", "contents", "Contents"),
        Binding("question_mark", "help", "Help"),
        Binding("f1", "help", "Help", show=False),
        Binding("w", "toggle_width", "Width"),
        Binding("c", "cycle_theme", "Theme"),
        Binding("r", "reload", "Reload"),
        Binding("g", "scroll_top", "Top", show=False),
        Binding("shift+g", "scroll_bottom", "Bottom", show=False),
        Binding("j", "scroll_line_down", "Line down", show=False),
        Binding("k", "scroll_line_up", "Line up", show=False),
        Binding("space", "page_down", "Page down", show=False),
        Binding("b", "page_up", "Page up", show=False),
        Binding("left_square_bracket", "prev_file", "Previous file", show=False),
        Binding("right_square_bracket", "next_file", "Next file", show=False),
        Binding("ctrl+c", "quit", "Quit", show=False, priority=True),
    ]

    def __init__(
        self,
        paths: list[Path] | None = None,
        flavor: str | Flavor | None = None,
        theme: str | None = None,
        wide: bool = False,
    ) -> None:
        super().__init__()
        self.paths = paths or []
        if isinstance(flavor, Flavor):
            self.flavor = flavor
        elif flavor:
            self.flavor = get_flavor(flavor)
        else:
            self.flavor = DEFAULT_FLAVOR
        self.palette = PALETTES.get(theme or "", DEFAULT_PALETTE)
        self.wide = wide
        self.index = 0
        self.source = ""
        self.file_label = "welcome"
        self.headings: list[Heading] = []

    # -- lifecycle ---------------------------------------------------

    def get_css_variables(self) -> dict[str, str]:
        variables = super().get_css_variables()
        palette = getattr(self, "palette", DEFAULT_PALETTE)
        variables.update(palette.css_variables())
        return variables

    def compose(self) -> ComposeResult:
        yield DocumentView()
        yield StatusBar()

    async def on_mount(self) -> None:
        for palette in PALETTES.values():
            self.register_theme(palette.to_textual_theme())
        self.theme = self.palette.theme_name

        view = self.query_one(DocumentView)
        if self.wide:
            view.add_class("wide")
        view.focus()

        self._load_source()
        await self._render_current(preserve=False)

    # -- document loading -------------------------------------------

    def _load_source(self) -> None:
        if not self.paths:
            self.source = _welcome_markdown()
            self.file_label = "welcome"
            return

        path = self.paths[self.index % len(self.paths)]
        self.file_label = path.name
        try:
            self.source = path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError as error:
            self.source = _error_markdown(path, error)
        self.title = f"mded · {path.name}"

    async def _render_current(self, preserve: bool) -> None:
        view = self.query_one(DocumentView)
        fraction = view.scroll_fraction() if preserve else 0.0

        try:
            rendered = render_markdown(self.source, self.flavor, self.palette)
        except Exception as error:  # pragma: no cover - defensive
            self.headings = []
            rendered_source = _error_markdown(Path(self.file_label), error)
            rendered = render_markdown(rendered_source, self.flavor, self.palette)

        page = view.page
        await page.remove_children()
        self.headings = rendered.headings
        await page.mount_all(rendered.widgets)
        self.call_after_refresh(view.restore_fraction, fraction)
        self._update_status()

    # -- status ------------------------------------------------------

    def _update_status(self, message: str | None = None) -> None:
        view = self.query_one(DocumentView)
        percent = round(view.scroll_fraction() * 100)
        status = self.query_one(StatusBar)
        status.update_status(self.file_label, self.flavor.name, self.palette, percent)
        if message:
            status.flash(message, self.palette)

    def on_document_view_progress(self, message: DocumentView.Progress) -> None:
        if not self.is_mounted:
            return
        status = self.query_one(StatusBar)
        status.update_status(self.file_label, self.flavor.name, self.palette, message.percent)

    def on_resize(self) -> None:
        if self.is_mounted:
            self._update_status()

    # -- actions: view ----------------------------------------------

    async def action_cycle_flavor(self) -> None:
        ids = list(FLAVORS)
        next_id = ids[(ids.index(self.flavor.id) + 1) % len(ids)]
        self.flavor = get_flavor(next_id)
        self._update_status(message=f"flavour · {self.flavor.name}")
        await self._render_current(preserve=True)

    def action_pick_flavor(self) -> None:
        self.push_screen(FlavorScreen(self.flavor), self._flavor_selected)

    def _flavor_selected(self, flavor_id: str | None) -> None:
        if flavor_id is None:
            return
        self.flavor = get_flavor(flavor_id)
        self._update_status(message=f"flavour · {self.flavor.name}")
        self.run_worker(self._render_current(preserve=True), group="render", exclusive=True)

    def action_contents(self) -> None:
        if not self.headings:
            self._update_status(message="no headings in this document")
            return
        self.push_screen(TocScreen(self.headings, self.palette), self._toc_selected)

    def _toc_selected(self, index: int | None) -> None:
        if index is None or not (0 <= index < len(self.headings)):
            return
        view = self.query_one(DocumentView)
        view.scroll_to_widget(self.headings[index].widget, animate=False, top=True)
        view.focus()

    def action_help(self) -> None:
        self.push_screen(HelpScreen(self.palette, __version__))

    def action_toggle_width(self) -> None:
        self.wide = not self.wide
        view = self.query_one(DocumentView)
        if self.wide:
            view.add_class("wide")
        else:
            view.remove_class("wide")
        self._update_status(message="full width" if self.wide else "readable width")

    async def action_cycle_theme(self) -> None:
        palettes = list(PALETTES.values())
        index = next((i for i, palette in enumerate(palettes) if palette.id == self.palette.id), -1)
        self.palette = palettes[(index + 1) % len(palettes)]
        self.theme = self.palette.theme_name
        self._update_status(message=f"theme · {self.palette.label}")
        await self._render_current(preserve=True)

    async def action_reload(self) -> None:
        if not self.paths:
            self._update_status(message="nothing to reload")
            return
        self._load_source()
        self._update_status(message="reloaded from disk")
        await self._render_current(preserve=True)

    async def action_prev_file(self) -> None:
        await self._switch_file(-1)

    async def action_next_file(self) -> None:
        await self._switch_file(1)

    async def _switch_file(self, step: int) -> None:
        if len(self.paths) < 2:
            return
        self.index = (self.index + step) % len(self.paths)
        self._load_source()
        await self._render_current(preserve=False)
        self._update_status(message=self.file_label)

    # -- actions: scrolling -----------------------------------------

    def action_scroll_top(self) -> None:
        self.query_one(DocumentView).scroll_home(animate=False)

    def action_scroll_bottom(self) -> None:
        self.query_one(DocumentView).scroll_end(animate=False)

    def action_scroll_line_down(self) -> None:
        self.query_one(DocumentView).scroll_relative(y=1, animate=False)

    def action_scroll_line_up(self) -> None:
        self.query_one(DocumentView).scroll_relative(y=-1, animate=False)

    def action_page_down(self) -> None:
        self.query_one(DocumentView).scroll_page_down(animate=False)

    def action_page_up(self) -> None:
        self.query_one(DocumentView).scroll_page_up(animate=False)


def _welcome_markdown() -> str:
    flavors = "\n".join(f"- **{flavor.name}** — {flavor.summary}" for flavor in FLAVORS.values())
    return f"""# mded

A quiet Markdown viewer for the terminal. **Phase 1** is read-only: the
renderer is the product, and this page is rendered with it.

## Open a file

```console
mded README.md
mded notes.md --flavor pandoc --theme paper
```

Pass several files and move between them with `[` and `]`.

## Flavours

{flavors}

Press `f` to cycle a flavour and `shift+f` to pick one. The document is
re-parsed and re-rendered in place.

## Try it

- **Bold**, *italic*, ~~struck through~~ and `inline code`
- [A link](https://github.com/spair2k/mded)
- Nested lists
  - with a second level
  - and a third
- Task lists in GFM / Pandoc: [x] done, [ ] not done
- Footnotes[^1], definition lists and tables, where the flavour supports them

> The interface stays out of the way. Press `?` for keys,
> `t` for contents, `w` for full width, `c` for the other theme.

---

[^1]: Front matter, footnotes and deflists are dialect features — switch with `f`.
"""


def _error_markdown(path: Path, error: Exception) -> str:
    return f"""# Can't open this document

`{path}`

> {error}

Use `r` to try again after fixing the file, or `q` to quit.
"""


__all__ = ["MdedApp"]
