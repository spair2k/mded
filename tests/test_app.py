from __future__ import annotations

import asyncio
from pathlib import Path

from textual.widgets import Static

from mded.app import MdedApp
from mded.screens import FlavorScreen, HelpScreen, TocScreen
from mded.theme import INK, PAPER

SHOWCASE = Path(__file__).parents[1] / "examples" / "showcase.md"
README = Path(__file__).parents[1] / "README.md"


def run(coro):
    return asyncio.run(coro)


def test_app_renders_and_switches_flavor() -> None:
    async def main() -> None:
        app = MdedApp(paths=[SHOWCASE], theme="ink")
        async with app.run_test(size=(110, 36)) as pilot:
            await pilot.pause()
            assert app.flavor.id == "gfm"
            assert len(app.headings) == 9
            assert len(app.query(".md-heading")) > 0
            assert app.theme == "mded-ink"

            await pilot.press("f")
            await pilot.pause()
            assert app.flavor.id == "markdown-extra"

            await pilot.press("shift+f")
            await pilot.pause()
            assert isinstance(app.screen, FlavorScreen)
            await pilot.press("down", "enter")
            await pilot.pause()
            assert not isinstance(app.screen, FlavorScreen)
            assert app.flavor.id in {"commonmark", "gfm", "markdown-extra", "pandoc"}

    run(main())


def test_toc_and_help_screens() -> None:
    async def main() -> None:
        app = MdedApp(paths=[SHOWCASE])
        async with app.run_test(size=(100, 32)) as pilot:
            await pilot.pause()
            await pilot.press("t")
            await pilot.pause()
            assert isinstance(app.screen, TocScreen)
            await pilot.press("down", "enter")
            await pilot.pause()
            assert not isinstance(app.screen, TocScreen)

            await pilot.press("question_mark")
            await pilot.pause()
            assert isinstance(app.screen, HelpScreen)
            await pilot.press("escape")
            await pilot.pause()
            assert not isinstance(app.screen, HelpScreen)

    run(main())


def test_theme_and_width_toggle() -> None:
    async def main() -> None:
        app = MdedApp(paths=[SHOWCASE], theme="ink")
        async with app.run_test(size=(100, 32)) as pilot:
            await pilot.pause()
            await pilot.press("c")
            await pilot.pause()
            assert app.theme == "mded-paper"

            await pilot.press("w")
            await pilot.pause()
            assert app.wide is True
            assert app.query_one("#scroller").has_class("wide")

            await pilot.press("w")
            await pilot.pause()
            assert app.wide is False
            assert not app.query_one("#scroller").has_class("wide")

    run(main())


def test_theme_switch_repaints_quote_text() -> None:
    async def main() -> None:
        app = MdedApp(paths=[SHOWCASE], theme="ink")
        async with app.run_test(size=(100, 32)) as pilot:
            await pilot.pause()
            quote = app.query(".md-quote .md-paragraph").first()
            assert quote.styles.color.hex.lower() == INK.quote

            await pilot.press("c")
            await pilot.pause()
            quote = app.query(".md-quote .md-paragraph").first()
            assert quote.styles.color.hex.lower() == PAPER.quote

            span_colors = {
                span.style.color.triplet.hex
                for span in quote.content.spans
                if span.style.color is not None
            }
            assert INK.quote not in span_colors
            assert PAPER.quote in span_colors

    run(main())


def test_scrolling_updates_position() -> None:
    async def main() -> None:
        app = MdedApp(paths=[SHOWCASE])
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause()
            view = app.query_one("#scroller")
            assert view.scroll_y == 0
            await pilot.press("space")
            await pilot.pause()
            assert view.scroll_y > 0
            await pilot.press("g")
            await pilot.pause()
            assert view.scroll_y == 0
            await pilot.press("shift+g")
            await pilot.pause()
            assert view.scroll_y > 0

    run(main())


def test_multiple_files_switch() -> None:
    async def main() -> None:
        app = MdedApp(paths=[SHOWCASE, README])
        async with app.run_test(size=(100, 30)) as pilot:
            await pilot.pause()
            assert app.file_label == "showcase.md"
            await pilot.press("right_square_bracket")
            await pilot.pause()
            assert app.file_label == "README.md"
            await pilot.press("left_square_bracket")
            await pilot.pause()
            assert app.file_label == "showcase.md"

    run(main())


def test_welcome_without_files() -> None:
    async def main() -> None:
        app = MdedApp()
        async with app.run_test(size=(90, 28)) as pilot:
            await pilot.pause()
            assert app.file_label == "welcome"
            assert app.headings
            assert app.query_one("#status-main", Static)

    run(main())


def test_unreadable_file_shows_error_page() -> None:
    async def main() -> None:
        app = MdedApp(paths=[SHOWCASE.parent / "not-here.md"])
        async with app.run_test(size=(90, 28)) as pilot:
            await pilot.pause()
            assert app.headings
            assert "Can't open" in app.headings[0].text

    run(main())
