from __future__ import annotations

from dataclasses import replace

from mded.theme import INK, PALETTES, PAPER


def _channel(value: int) -> float:
    srgb = value / 255
    return srgb / 12.92 if srgb <= 0.03928 else ((srgb + 0.055) / 1.055) ** 2.4


def _luminance(color: str) -> float:
    r, g, b = (int(color[i : i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast(first: str, second: str) -> float:
    high, low = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def test_every_palette_is_readable() -> None:
    for palette in PALETTES.values():
        assert contrast(palette.foreground, palette.background) >= 7, palette.id
        assert contrast(palette.quote, palette.background) >= 4.5, palette.id
        assert contrast(palette.heading, palette.background) >= 7, palette.id
        assert contrast(palette.dim, palette.background) >= 4.0, palette.id


def test_quote_is_derived_from_foreground() -> None:
    """A quote must be a quiet version of the body text, never an unrelated colour."""
    for palette in PALETTES.values():
        assert palette.quote != palette.foreground
        assert palette.quote != palette.background
        assert contrast(palette.quote, palette.background) < contrast(
            palette.foreground, palette.background
        ), palette.id


def test_quote_tracks_a_custom_dark_theme() -> None:
    custom = replace(INK, id="custom", background="#000000", foreground="#00ff00", quote="")
    assert contrast(custom.quote, custom.background) >= 4.5
    assert custom.quote.startswith("#0")


def test_explicit_quote_is_kept() -> None:
    custom = replace(PAPER, quote="#123456")
    assert custom.quote == "#123456"
