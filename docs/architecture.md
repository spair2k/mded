# Architecture

`mded` is deliberately small. Phase 1 is a viewer, but the pipeline is shaped
so phase 2 can attach an editor without replacing the rendering core.

## Pipeline

```text
CLI (cli.py)
  └─ MdedApp (app.py)
       ├─ DocumentView (widgets.py)  … scrollable page
       │    └─ render_markdown() (render.py)
       │         ├─ Flavor.build() (flavors.py) → markdown-it tokens
       │         ├─ build_tree() (model.py)      → nested Node tree
       │         ├─ MarkdownRenderer            → Textual widgets
       │         │    └─ InlineRenderer (inline.py) → Rich Text
       │         └─ RenderedDocument            → widgets + headings + title
       ├─ StatusBar (widgets.py)
       └─ modal screens (screens.py)
```

The parser is **not** Textual's `Markdown` widget. Rendering from the token
tree gives each block its own widget, which is what makes the visual language
controllable now and interactive later.

## Modules

| Module | Responsibility |
| --- | --- |
| `cli.py` | argument parsing, file validation, entry point |
| `app.py` | screen composition, file state, actions, re-rendering |
| `flavors.py` | declarative Markdown dialect registry |
| `model.py` | token → `Node` tree, plain-text extraction |
| `inline.py` | inline tokens → styled `rich.text.Text` |
| `render.py` | block tokens → Textual widgets, table/heading extraction |
| `widgets.py` | `DocumentView`, responsive `StatusBar` |
| `screens.py` | contents, flavour picker, help modal |
| `theme.py` | Ink/Paper palettes, Textual themes, Pygments theme |
| `styles/app.tcss` | all layout and colour, referenced through CSS variables |

## Flavours

A flavour is data, not a subclass:

```python
Flavor(
    id="gfm",
    name="GitHub (GFM)",
    preset="gfm-like",
    options={"linkify": True},
    enable=(),
    plugins=(tasklists_plugin, footnote_plugin, front_matter_plugin),
    features=("tables", "tasklists", "footnotes"),
)
```

`Flavor.build()` returns a fresh `MarkdownIt`, so switching dialects cannot
leak parser state. To add Obsidian/MyST, add an entry to `FLAVORS`; the
renderer already handles any token type it recognises and ignores unknown
blocks. Supporting a new syntax node means adding a branch in
`MarkdownRenderer._block` (or an inline branch in `InlineRenderer`).

## Styling

Two palettes (`ink`, `paper`) declare semantic colours: `heading`, `dim`,
`accent`, `mark`, `rule`, `code_bg`. Blockquote text is not pinned: it is
derived from `foreground` mixed 82% towards `background`, so any future theme
gets a readable quote automatically, and blockquote text inherits that colour
for emphasis and images instead of snapping back to body text.

Colours are exposed twice:

1. as Textual theme variables for `app.tcss` via `App.get_css_variables()`
   (custom variables must exist before the stylesheet is parsed);
2. as plain strings for Rich styles baked into inline text, tables and syntax
   highlighting at render time.

Because Rich styles are baked, changing a theme re-renders the document. CSS
variables update immediately; the re-render keeps both halves in sync.

`tests/test_theme.py` enforces the contract: body text ≥ 7:1 contrast against
the page, secondary text and quotes ≥ 4.5:1. Add a palette and the test tells
you whether it is legible.

## Phase 2 shape

The split editor should reuse `MarkdownRenderer` unchanged:

```text
Screen
├─ SourceEditor (TextArea)       left, focusable, mouse selection
├─ MarkdownPreview (DocumentView) right, render_markdown() on change
└─ StatusBar                      mode, file, cursor, flavour
```

Planned pieces:

- debounce source changes and re-render the preview;
- map source lines to heading/block widgets for scroll sync;
- text-style actions that wrap the selection (`**`, `*`, `` ` ``, links);
- block actions for headings, lists, quotes and task states;
- save/dirty state and safe reload when the file changes on disk;
- remember flavour/theme per document.

The renderer currently builds a fresh widget tree per render. That is fast
enough for typical notes; if large documents become slow, block widgets can be
keyed by source range and diffed instead of rebuilt.

## Testing

`pytest` runs the parser, renderer and app headless:

- `test_flavors.py` — presets and extension tokens;
- `test_inline.py` — Rich text, links, footnotes, breaks;
- `test_render.py` — widget classes, lists, tables, flavour differences;
- `test_app.py` — Textual pilot: scrolling, flavours, dialogs, themes, files;
- `test_cli.py` — argument defaults and errors.

Run:

```console
uv run pytest
```

## Packaging

`scripts/build.py` wraps PyInstaller; `packaging/entry.py` is the frozen entry
point (same as `python -m mded`).

| Mode | Size | Cold start | Notes |
| --- | --- | --- | --- |
| `--onefile` | ~16 MB | ~1.7 s | single file, unpacks to temp each run |
| `--onedir` | ~33 MB | ~0.35 s | folder, best for installers |

Three things break naive freezing and are handled in the script:

1. `CSS_PATH = "styles/app.tcss"` is resolved next to the `mded` package, so
   the stylesheet must be added as data (`--add-data ...;mded/styles`).
2. Textual, Rich, `markdown_it`, `mdit_py_plugins` and `linkify_it` load data
   files at runtime; `--collect-all` keeps them intact.
3. The Markdown plugins are imported by name from `flavors.py`, so they are
   collected explicitly rather than left to import analysis.

The result is a console executable: it still needs a terminal, so Windows
builds should be marked as such in the installer, and macOS builds need
signing/notarisation to open without a warning.

PyInstaller is not a cross-compiler. CI would need one job per platform
(`windows-latest`, `macos-latest`, `ubuntu-latest`), each running
`uv sync --extra build && uv run python scripts/build.py` and uploading
`dist/`. For users who already have Python, `uv tool install` remains smaller
and faster to update.

The screenshot used in the README is generated from a headless app:

```console
uv run python scripts/screenshot.py
```
