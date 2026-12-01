"""Colour palettes and Textual themes for mded.

The visual direction is deliberately quiet: one background, one foreground,
a single accent and a single warm marker colour.  Everything else is spacing.
"""

from __future__ import annotations

from dataclasses import dataclass

from pygments.style import Style as PygmentsStyle
from pygments.token import (
    Comment,
    Error,
    Generic,
    Keyword,
    Name,
    Number,
    Operator,
    Punctuation,
    String,
)
from pygments.token import Text as TokenText
from rich.syntax import PygmentsSyntaxTheme
from textual.app import Theme

from mded import __version__


def _mix(foreground: str, background: str, amount: float) -> str:
    """Blend ``foreground`` into ``background``.

    ``amount`` is the share of the foreground: 1.0 gives the text colour,
    0.0 the page colour.  Used to derive secondary text that always follows
    the theme's main colour instead of being pinned per palette.
    """
    fg = [int(foreground[i : i + 2], 16) for i in (1, 3, 5)]
    bg = [int(background[i : i + 2], 16) for i in (1, 3, 5)]
    mixed = [round(f * amount + b * (1 - amount)) for f, b in zip(fg, bg, strict=True)]
    return "#{:02x}{:02x}{:02x}".format(*mixed)


@dataclass(frozen=True)
class Palette:
    """A small, opinionated set of colours used by both CSS and Rich."""

    id: str
    label: str
    dark: bool
    background: str
    surface: str
    foreground: str
    dim: str
    heading: str
    accent: str
    mark: str
    rule: str
    code_bg: str
    code_fg: str
    quote: str = ""

    def __post_init__(self) -> None:
        # Quote text is the main text colour pulled towards the page, so every
        # palette (including future dark ones) keeps a readable blockquote.
        if not self.quote:
            object.__setattr__(self, "quote", _mix(self.foreground, self.background, 0.82))

    @property
    def theme_name(self) -> str:
        return f"mded-{self.id}"

    def css_variables(self) -> dict[str, str]:
        """Variables consumed by ``app.tcss``."""
        return {
            "md-heading": self.heading,
            "md-dim": self.dim,
            "md-accent": self.accent,
            "md-mark": self.mark,
            "md-rule": self.rule,
            "md-code-bg": self.code_bg,
            "md-code-fg": self.code_fg,
            "md-quote": self.quote,
        }

    def to_textual_theme(self) -> Theme:
        return Theme(
            name=self.theme_name,
            primary=self.accent,
            secondary=self.mark,
            warning=self.mark,
            error="#d98b8b" if self.dark else "#a83a3a",
            success="#8fbf9f" if self.dark else "#2f6b45",
            accent=self.accent,
            foreground=self.foreground,
            background=self.background,
            surface=self.surface,
            panel=self.surface,
            boost=self.heading,
            dark=self.dark,
            variables=self.css_variables(),
        )


INK = Palette(
    id="ink",
    label="Ink",
    dark=True,
    background="#0e1013",
    surface="#14171b",
    foreground="#c9ced6",
    dim="#7e8288",
    heading="#f1f3f6",
    accent="#a9c7fa",
    mark="#c8a76b",
    rule="#262b33",
    code_bg="#171b21",
    code_fg="#c9ced6",
)

PAPER = Palette(
    id="paper",
    label="Paper",
    dark=False,
    background="#fcfbf8",
    surface="#f2f0ea",
    foreground="#2c3037",
    dim="#6a6d71",
    heading="#12151a",
    accent="#33609c",
    mark="#9b6d34",
    rule="#e1ddd3",
    code_bg="#f2efe7",
    code_fg="#33373d",
)

PALETTES: dict[str, Palette] = {palette.id: palette for palette in (INK, PAPER)}
DEFAULT_PALETTE = INK


def syntax_theme(palette: Palette) -> PygmentsSyntaxTheme:
    """A Pygments theme built from the same quiet palette as the document."""

    class MdedCode(PygmentsStyle):
        background_color = palette.code_bg
        default_style = palette.code_fg
        styles = {
            TokenText: palette.code_fg,
            Comment: f"italic {palette.dim}",
            Keyword: f"bold {palette.accent}",
            Keyword.Type: palette.accent,
            Name: palette.foreground,
            Name.Function: palette.heading,
            Name.Class: f"bold {palette.mark}",
            Name.Namespace: palette.mark,
            Name.Builtin: palette.accent,
            Name.Decorator: palette.mark,
            String: palette.mark,
            Number: palette.accent,
            Operator: palette.dim,
            Punctuation: palette.dim,
            Generic.Heading: f"bold {palette.heading}",
            Generic.Subheading: f"bold {palette.heading}",
            Generic.Emph: "italic",
            Generic.Strong: "bold",
            Error: palette.accent,
        }

    return PygmentsSyntaxTheme(MdedCode)


__all__ = [
    "Palette",
    "PALETTES",
    "DEFAULT_PALETTE",
    "INK",
    "PAPER",
    "syntax_theme",
    "__version__",
]
