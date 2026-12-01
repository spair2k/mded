"""Entry point for standalone packaging (PyInstaller/Nuitka)."""

from mded.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
