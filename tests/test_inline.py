from __future__ import annotations

from rich.text import Text

from mded.flavors import GFM
from mded.inline import InlineRenderer
from mded.model import build_tree
from mded.theme import INK


def inline_text(source: str) -> Text:
    root = build_tree(GFM.parse(source))
    paragraph = _find(root, "paragraph_open")
    assert paragraph is not None
    inline = paragraph.find("inline")
    assert inline is not None
    return InlineRenderer(INK).render(inline)


def _find(node, token_type: str):
    for child in node.children:
        if child.type == token_type:
            return child
        found = _find(child, token_type)
        if found is not None:
            return found
    return None


def test_plain_and_inline_markup() -> None:
    text = inline_text("a **bold** and *italic* and `code`[^1]\n\n[^1]: note\n")
    assert text.plain == "a bold and italic and  code [1]"
    assert any(span.style.bold for span in text.spans)
    assert any(span.style.italic for span in text.spans)
    assert any(span.style.bgcolor is not None for span in text.spans)


def test_links_keep_href_and_style() -> None:
    text = inline_text("[site](https://example.com)")
    assert text.plain == "site"
    links = [span.style.link for span in text.spans if span.style.link]
    assert links == ["https://example.com"]


def test_soft_and_hard_breaks() -> None:
    assert inline_text("a\nb").plain == "a b"
    assert inline_text("a  \nb").plain == "a\nb"


def test_image_placeholder_and_html() -> None:
    assert inline_text("![diagram](x.png)").plain == " ▧ diagram"
    assert inline_text("a <br> b").plain == "a \n b"
    assert "<kbd>" in inline_text("literal HTML <kbd>x</kbd>").plain


def test_task_checkbox_is_left_to_the_list_renderer() -> None:
    text = inline_text("- [x] done\n")
    assert "task-list-item-checkbox" not in text.plain
    assert "done" in text.plain
