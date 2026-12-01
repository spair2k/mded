from __future__ import annotations

from mded.flavors import COMMONMARK, FLAVORS, GFM, MARKDOWN_EXTRA, PANDOC, get_flavor


def test_all_flavors_build() -> None:
    for flavor in FLAVORS.values():
        parser = flavor.build()
        assert parser is not None


def test_unknown_flavor_raises() -> None:
    try:
        get_flavor("nope")
    except ValueError as error:
        assert "commonmark" in str(error)
    else:  # pragma: no cover
        raise AssertionError("expected ValueError")


def test_gfm_enables_tables_and_strikethrough() -> None:
    tokens = GFM.parse("| a |\n| - |\n| b |\n\n~~gone~~\n")
    types = {token.type for token in tokens}
    assert "table_open" in types
    inline = [token for token in tokens if token.type == "inline"][-1]
    assert inline.children is not None
    assert any(child.type == "s_open" for child in inline.children)


def test_commonmark_has_no_extension_tokens() -> None:
    types = {token.type for token in COMMONMARK.parse("| a |\n| - |\n| b |\n")}
    assert "table_open" not in types


def test_markdown_extra_definition_lists() -> None:
    types = {token.type for token in MARKDOWN_EXTRA.parse("Term\n: meaning\n")}
    assert "dl_open" in types


def test_pandoc_strikeout() -> None:
    tokens = PANDOC.parse("~~gone~~")
    inline = next(token for token in tokens if token.type == "inline")
    assert any(child.type == "s_open" for child in inline.children or [])


def test_tasklists_are_marked() -> None:
    tokens = GFM.parse("- [x] done\n- [ ] todo\n")
    item = next(token for token in tokens if token.type == "list_item_open")
    assert "task-list-item" in (item.attrs or {}).get("class", "")
