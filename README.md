# Markdown Editor (mded)

A minimalist terminal Markdown viewer built with **Python + Textual**.

`mded` renders Markdown as quiet, readable text instead of a wall of frames.
Structure comes from spacing, weight and a single warm marker colour — no
panels around every paragraph, no zebra tables, no chrome that competes with
the document.

<p align="center">
  <img src="docs/screenshot.png" alt="mded rendering the showcase document" width="960">
</p>

> **Status: phase 1 — read-only viewer.** The renderer and visual language are
> being settled. Phase 2 turns the same renderer into a split editor with a
> live preview, mouse support and hotkeys for restyling elements. See the
> [roadmap](#roadmap).

## Install

Requires Python 3.10+.

```console
uv tool install git+https://github.com/spair2k/mded
# or, from a checkout
uv sync
uv run mded README.md
```

## Use

```console
mded README.md
mded notes.md journal.md --flavor pandoc --theme paper
mded --list-flavors
```

With no arguments `mded` opens a short welcome document rendered by itself.

### Keys

| Key | Action |
| --- | --- |
| `↑` `↓` / `j` `k` | scroll one line |
| `space` / `b` | page down / up |
| `g` / `G` | top / bottom |
| mouse wheel | scroll |
| `f` | cycle Markdown flavour |
| `shift+f` | pick a flavour |
| `t` | table of contents |
| `w` | readable / full width |
| `c` | switch theme (Ink / Paper) |
| `r` | reload the file from disk |
| `[` / `]` | previous / next file |
| `?` | help |
| `q` | quit |

The status bar is clickable: hints open the help screen, the flavour picker,
the table of contents, or quit.

### Flavours

The same file can be read through several popular dialects. The parser is
re-created and the document re-rendered in place; scroll position is kept.

| Flavour | What it adds |
| --- | --- |
| `commonmark` | strict CommonMark 0.31 |
| `gfm` | tables, strikethrough, task lists, autolinks, footnotes |
| `markdown-extra` | tables, footnotes, definition lists, attributes |
| `pandoc` | tables, footnotes, definition lists, task lists, strikeout |

Front matter is accepted by every flavour and shown as quiet metadata.

## Design

- **Text first.** Widgets are generated from a markdown-it token tree, not
  from a monolithic Rich renderable, so every block can be styled and later
  made interactive.
- **One accent.** Links are the only underlined element; markers are warm and
  muted; everything else is foreground or dim.
- **A readable column.** The page is capped at 106 columns and centred; `w`
  removes the cap. At 80 columns the text still has room to breathe.
- **No permanent chrome.** A one-line status bar is the only fixed UI.
- **Dialects are data.** A flavour is a `MarkdownIt` preset plus plugins in
  [`flavors.py`](src/mded/flavors.py); adding Obsidian or MyST is one entry.

See [docs/architecture.md](docs/architecture.md) for the module map and the
token-to-widget pipeline.

## Roadmap

**Phase 1 — render (current)**

- [x] terminal viewer, scroll and resize
- [x] CommonMark / GFM / Markdown Extra / Pandoc profiles
- [x] headings, lists, quotes, code, tables, footnotes, deflists, metadata
- [x] table of contents, flavour picker, themes, widths
- [x] mouse-wheel scrolling and clickable status bar
- [x] headless test suite covering parser, renderer, app and CLI
- [ ] more edge-case fidelity (nested HTML, math, wide CJK/emoji)

**Phase 2 — edit**

- split view: source editor on the left, live preview on the right
- synchronised scrolling and cursor-anchored preview
- mouse selection plus hotkeys for bold, italic, code, links, headings
- structural editing: lists, quotes, tables, task states
- save/reload safety, per-file flavour memory, external editor hand-off

## Development

```console
uv sync --extra dev
uv run pytest
uv run mded examples/showcase.md
```

Rendering is tested headlessly with Textual's pilot; tests do not need a TTY.

### Standalone binary

```console
uv sync --extra build
uv run python scripts/build.py            # dist/mded.exe   (~16 MB)
uv run python scripts/build.py --onedir   # dist/mded/      (~33 MB)
```

A one-file build unpacks itself on launch (about 1.7 s to first paint); the
folder build starts in about 0.35 s. PyInstaller cannot cross-compile, so each
platform's artefact must be built on that platform.

Two things beyond the imports need to be bundled: the data files shipped by
Textual, Rich and the Markdown plugins, and `src/mded/styles/app.tcss`.
`scripts/build.py` collects the former and adds the latter explicitly.

## License

MIT — see [LICENSE](LICENSE).
