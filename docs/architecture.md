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
`accent`, `mark`, `rule`, `code_bg`, `quote`. They are exposed twice:

1. as Textual theme variables for `app.tcss` via `App.get_css_variables()`
   (custom variables must exist before the stylesheet is parsed);
2. as plain strings for Rich styles baked into inline text, tables and syntax
   highlighting at render time.

Because Rich styles are baked, changing a theme re-renders the document. CSS
variables update immediately; the re-render keeps both halves in sync.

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

The screenshot used in the README is generated from a headless app:

```console
uv run python scripts/screenshot.py
```
