"""Command line entry point."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from mded import __version__
from mded.flavors import DEFAULT_FLAVOR, FLAVORS
from mded.theme import DEFAULT_PALETTE, PALETTES


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mded",
        description="A minimalist terminal Markdown viewer, rendered with Textual.",
        epilog=(
            "Keys: q quit · f flavour · shift+f picker · t contents · "
            "w width · c theme · r reload · ? help"
        ),
    )
    parser.add_argument("files", nargs="*", metavar="FILE", help="Markdown files to view")
    parser.add_argument(
        "--flavor",
        choices=list(FLAVORS),
        default=DEFAULT_FLAVOR.id,
        help=f"Markdown dialect (default: {DEFAULT_FLAVOR.id})",
    )
    parser.add_argument(
        "--theme",
        choices=list(PALETTES),
        default=DEFAULT_PALETTE.id,
        help=f"colour theme (default: {DEFAULT_PALETTE.id})",
    )
    parser.add_argument("--wide", action="store_true", help="start with the full terminal width")
    parser.add_argument("--list-flavors", action="store_true", help="list dialects and exit")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.list_flavors:
        for flavor in FLAVORS.values():
            print(f"{flavor.id:<16} {flavor.name:<18} {flavor.summary}")
        return 0

    paths = [Path(name).expanduser() for name in args.files]
    missing = [path for path in paths if not path.is_file()]
    if missing:
        for path in missing:
            print(f"mded: not a file: {path}", file=sys.stderr)
        return 2

    from mded.app import MdedApp

    app = MdedApp(paths=paths, flavor=args.flavor, theme=args.theme, wide=args.wide)
    app.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
