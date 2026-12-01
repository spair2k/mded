---
title: mded showcase
author: mded
tags: [markdown, terminal, textual]
---

# The quiet Markdown viewer

A rendered document should feel like text, not like a form. **mded** keeps the
chrome out of the way: no borders around paragraphs, no zebra tables, no
panels. Structure comes from spacing, weight and one warm marker colour.

## What it renders

This file exercises the block and inline vocabulary the viewer supports.
Switch dialects with `f` and watch the same source produce different results.

### Inline styles

Regular text sits next to **bold**, *italic*, ***both***, ~~strikethrough~~
and `inline code`. Links such as [the Textual project](https://textual.textualize.io)
are underlined and clickable in terminals that support OSC 8. Images get a
quiet placeholder: ![a small diagram](images/diagram.png).

Hard line breaks work too:  
this line starts after a break. A footnote reference[^note] is a link to the
notes at the bottom.

### Lists

- A short item
- An item with **markup**, `code` and a [link](https://example.com)
- An item with a nested list
  - second level
  - another second-level item
    - third level, still readable
- A final item

1. Ordered lists keep their numbers
2. Even when items wrap across
   several lines in the terminal
3. And nested ordered lists
   1. count independently
   2. from their own start

- [x] Task lists look like checkboxes
- [ ] And unchecked tasks stay visible
- [ ] Works in GFM and Pandoc

### Code

```python
from textual.app import App

class Quiet(App):
    """The interface should disappear behind the text."""

    def on_mount(self) -> None:
        self.theme = "mded-ink"
```

```
A fenced block without a language stays plain.
    Indentation, alignment and  spaces  are preserved.
```

### Quotes and rules

> A block quote is a margin note, not a box.
>
> > Nested quotes step inward without adding noise.

---

### Tables

| Dialect | Tables | Footnotes | Task lists |
| :------ | :----: | :-------: | ---------: |
| CommonMark | — | — | — |
| GFM | yes | yes | yes |
| Markdown Extra | yes | yes | — |
| Pandoc | yes | yes | yes |

### Definition lists

Renderer
: Turns a token stream into a column of text.

Flavour
: A parser profile — CommonMark, GFM, Markdown Extra or Pandoc.

### Front matter

The YAML block at the top of this file is shown as quiet metadata when the
document is opened. It is part of the source, so it stays out of the
table of contents.

[^note]: Footnotes are rendered as a separate section with a short rule,
    keeping the body text uncluttered.
