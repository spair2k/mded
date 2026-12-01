from __future__ import annotations

from pathlib import Path

from mded.flavors import COMMONMARK, GFM, MARKDOWN_EXTRA, PANDOC
from mded.render import render_markdown
from mded.theme import INK

SHOWCASE = Path(__file__).parents[1] / "examples" / "showcase.md"


def _children(widget):
    children = list(widget.children)
    return children or list(getattr(widget, "_pending_children", []))


def _classes(widgets):
    found = set()
    for widget in widgets:
        found.update(widget.classes)
        found.update(_classes(_children(widget)))
    return found


def _text(widget) -> str:
    content = getattr(widget, "_Static__content", "")
    return getattr(content, "plain", str(content))


def _content(widget):
    return getattr(widget, "_Static__content", "")


def _descendants(widgets):
    for widget in widgets:
        yield widget
        yield from _descendants(_children(widget))


def test_showcase_renders_headings_and_title() -> None:
    source = SHOWCASE.read_text(encoding="utf-8")
    doc = render_markdown(source, GFM, INK)
    assert doc.title == "The quiet Markdown viewer"
    assert len(doc.headings) == 9
    assert doc.headings[0].level == 1
    assert doc.headings[1].text == "What it renders"


def test_gfm_specific_blocks() -> None:
    source = SHOWCASE.read_text(encoding="utf-8")
    classes = _classes(render_markdown(source, GFM, INK).widgets)
    assert {"md-table", "md-footnotes", "md-meta", "md-code", "md-quote"} <= classes


def test_flavor_specific_blocks_differ() -> None:
    source = SHOWCASE.read_text(encoding="utf-8")
    gfm = _classes(render_markdown(source, GFM, INK).widgets)
    commonmark = _classes(render_markdown(source, COMMONMARK, INK).widgets)
    extra = _classes(render_markdown(source, MARKDOWN_EXTRA, INK).widgets)
    pandoc = _classes(render_markdown(source, PANDOC, INK).widgets)

    assert "md-table" in gfm and "md-table" not in commonmark
    assert "md-dl" in extra and "md-dl" in pandoc
    assert "md-footnotes" in gfm and "md-footnotes" not in commonmark


def test_task_list_markers() -> None:
    source = "- [x] done\n- [ ] todo\n"
    doc = render_markdown(source, GFM, INK)
    markers = [widget for widget in _descendants(doc.widgets) if "md-list-marker" in widget.classes]
    assert [_text(marker) for marker in markers] == ["☑", "☐"]


def test_ordered_list_numbering() -> None:
    doc = render_markdown("1. one\n2. two\n", GFM, INK)
    markers = [widget for widget in _descendants(doc.widgets) if "md-list-marker" in widget.classes]
    assert [_text(marker) for marker in markers] == ["1.", "2."]


def test_unknown_code_language_falls_back_to_plain_text() -> None:
    doc = render_markdown("```not-a-real-lexer\nx = 1\n```\n", GFM, INK)
    assert "md-code" in doc.widgets[0].classes


def test_empty_document_is_safe() -> None:
    doc = render_markdown("", GFM, INK)
    assert doc.widgets == []
    assert doc.headings == []
    assert doc.title is None


def test_nested_lists_render_recursively() -> None:
    doc = render_markdown("- one\n  - two\n", GFM, INK)
    classes = _classes(doc.widgets)
    assert "md-list" in classes
    assert sum(1 for widget in _children(doc.widgets[0]) if "md-list-row" in widget.classes) == 1


def test_blockquote_text_uses_the_quote_colour() -> None:
    doc = render_markdown("> plain and **bold**\n", GFM, INK)
    quote = doc.widgets[0]
    assert "md-quote" in quote.classes
    paragraph = _children(quote)[0]
    content = _content(paragraph)
    assert content.plain == "plain and bold"
    colors = {span.style.color.triplet.hex for span in content.spans if span.style.color}
    assert colors == {INK.quote}
    assert any(span.style.bold for span in content.spans)
