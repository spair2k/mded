from __future__ import annotations

from pathlib import Path

from mded.cli import build_parser, main


def test_parser_defaults() -> None:
    args = build_parser().parse_args(["notes.md"])
    assert args.files == ["notes.md"]
    assert args.flavor == "gfm"
    assert args.theme == "ink"
    assert args.wide is False


def test_list_flavors(capsys) -> None:
    assert main(["--list-flavors"]) == 0
    output = capsys.readouterr().out
    for flavor in ("commonmark", "gfm", "markdown-extra", "pandoc"):
        assert flavor in output


def test_missing_file_is_reported(capsys, tmp_path: Path) -> None:
    missing = tmp_path / "nope.md"
    assert main([str(missing)]) == 2
    assert "not a file" in capsys.readouterr().err


def test_version_exits_cleanly() -> None:
    try:
        build_parser().parse_args(["--version"])
    except SystemExit as error:
        assert error.code == 0
    else:  # pragma: no cover
        raise AssertionError("--version should exit")
