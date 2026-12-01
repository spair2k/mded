"""Build a self-contained executable with PyInstaller.

    uv sync --extra build
    uv run python scripts/build.py            # one file, ~16 MB, ~1.7 s cold start
    uv run python scripts/build.py --onedir   # folder, ~33 MB, ~0.35 s start

The build is platform-specific: a Windows .exe must be built on Windows.
Textual, Rich and the Markdown plugins ship data files, so they are collected
in full; `mded`'s own stylesheet is added explicitly because PyInstaller only
tracks Python imports.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "packaging" / "entry.py"
STYLES = ROOT / "src" / "mded" / "styles"
DATA_PACKAGES = ("textual", "rich", "markdown_it", "mdit_py_plugins", "linkify_it")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--onedir", action="store_true", help="build a folder instead of one file")
    parser.add_argument("--name", default="mded", help="executable name (default: mded)")
    args = parser.parse_args()

    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onedir" if args.onedir else "--onefile",
        "--console",
        "--name",
        args.name,
        "--paths",
        str(ROOT / "src"),
        "--distpath",
        str(ROOT / "dist"),
        "--workpath",
        str(ROOT / "build" / "pyinstaller"),
        "--specpath",
        str(ROOT / "build"),
        "--add-data",
        f"{STYLES}{os.pathsep}mded/styles",
    ]
    for package in DATA_PACKAGES:
        command += ["--collect-all", package]
    command.append(str(ENTRY))

    print("running:", " ".join(command[1:3]), "...")
    result = subprocess.run(command, cwd=ROOT)
    if result.returncode:
        return result.returncode

    target = ROOT / "dist" / (args.name if args.onedir else f"{args.name}.exe")
    if sys.platform != "win32":
        target = ROOT / "dist" / args.name
    print(f"built {target.relative_to(ROOT)} ({_size(target):.1f} MB)")
    return 0


def _size(path: Path) -> float:
    if path.is_file():
        return path.stat().st_size / 1_000_000
    return sum(item.stat().st_size for item in path.rglob("*") if item.is_file()) / 1_000_000


if __name__ == "__main__":
    raise SystemExit(main())
