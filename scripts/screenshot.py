"""Generate the README screenshot from a headless Textual run."""

from __future__ import annotations

import asyncio
from pathlib import Path

from mded.app import MdedApp

ROOT = Path(__file__).resolve().parents[1]
SHOWCASE = ROOT / "examples" / "showcase.md"
OUTPUT = ROOT / "docs" / "screenshot.svg"


async def main() -> None:
    app = MdedApp(paths=[SHOWCASE], theme="ink")
    async with app.run_test(size=(120, 40)) as pilot:
        await pilot.pause()
        app.save_screenshot(str(OUTPUT))
    print(f"wrote {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    asyncio.run(main())
