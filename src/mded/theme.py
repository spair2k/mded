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
    quote: str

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
    dim="#737b86",
    heading="#f1f3f6",
    accent="#a9c7fa",
    mark="#c8a76b",
    rule="#262b33",
    code_bg="#171b21",
    code_fg="#c9ced6",
    quote="#9aa3ae",
)

PAPER = Palette(
    id="paper",
    label="Paper",
    dark=False,
    background="#fcfbf8",
    surface="#f2f0ea",
    foreground="#2c3037",
    dim="#858b94",
    heading="#12151a",
    accent="#33609c",
    mark="#9b6d34",
    rule="#e1ddd3",
    code_bg="#f2efe7",
    code_fg="#33373d",
    quote="#5f6670",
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
