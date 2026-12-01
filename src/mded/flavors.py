"""Markdown dialect profiles.

A flavour is just a configured ``MarkdownIt`` instance plus a human readable
label.  Adding a new dialect (Obsidian, MyST, ...) means adding one ``Flavor``
to ``FLAVORS`` — the renderer itself never needs to know about it.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

from markdown_it import MarkdownIt
from mdit_py_plugins.attrs import attrs_plugin
from mdit_py_plugins.deflist import deflist_plugin
from mdit_py_plugins.footnote import footnote_plugin
from mdit_py_plugins.front_matter import front_matter_plugin
from mdit_py_plugins.tasklists import tasklists_plugin

Plugin = Callable[[MarkdownIt], None]


@dataclass(frozen=True)
class Flavor:
    """A named Markdown dialect."""

    id: str
    name: str
    summary: str
    preset: str = "commonmark"
    options: Mapping[str, Any] = field(default_factory=dict)
    enable: tuple[str, ...] = ()
    plugins: tuple[Plugin, ...] = ()
    features: tuple[str, ...] = ()

    def build(self) -> MarkdownIt:
        """Create a fresh parser for this flavour."""
        md = MarkdownIt(self.preset, dict(self.options))
        if self.enable:
            md.enable(list(self.enable))
        for plugin in self.plugins:
            plugin(md)
        return md

    def parse(self, source: str):
        return self.build().parse(source)


def _front_matter(md: MarkdownIt) -> None:
    front_matter_plugin(md)


def _tasklists(md: MarkdownIt) -> None:
    tasklists_plugin(md)


def _attrs(md: MarkdownIt) -> None:
    attrs_plugin(md)


COMMONMARK = Flavor(
    id="commonmark",
    name="CommonMark",
    summary="Strict CommonMark 0.31. Front matter is tolerated and shown as metadata.",
    plugins=(_front_matter,),
    features=("headings", "lists", "fenced code", "links", "HTML"),
)

GFM = Flavor(
    id="gfm",
    name="GitHub (GFM)",
    summary="GitHub Flavored Markdown: tables, strikethrough, task lists, autolinks and footnotes.",
    preset="gfm-like",
    options={"linkify": True},
    plugins=(_tasklists, footnote_plugin, _front_matter),
    features=("tables", "strikethrough", "task lists", "autolinks", "footnotes"),
)

MARKDOWN_EXTRA = Flavor(
    id="markdown-extra",
    name="Markdown Extra",
    summary="PHP Markdown Extra: footnotes, definition lists and attribute blocks.",
    enable=("table",),
    plugins=(_front_matter, footnote_plugin, deflist_plugin, _attrs),
    features=("tables", "footnotes", "definition lists", "attributes"),
)

PANDOC = Flavor(
    id="pandoc",
    name="Pandoc",
    summary="Pandoc-style Markdown: footnotes, definition lists, task lists, strikeout.",
    enable=("table", "strikethrough"),
    plugins=(_front_matter, footnote_plugin, deflist_plugin, _tasklists),
    features=("tables", "footnotes", "definition lists", "task lists", "strikeout"),
)

FLAVORS: dict[str, Flavor] = {
    flavor.id: flavor for flavor in (COMMONMARK, GFM, MARKDOWN_EXTRA, PANDOC)
}
DEFAULT_FLAVOR = GFM


def get_flavor(value: str) -> Flavor:
    try:
        return FLAVORS[value]
    except KeyError as error:
        choices = ", ".join(FLAVORS)
        raise ValueError(f"Unknown Markdown flavour {value!r}; choose one of: {choices}") from error


__all__ = [
    "Flavor",
    "FLAVORS",
    "DEFAULT_FLAVOR",
    "get_flavor",
    "COMMONMARK",
    "GFM",
    "MARKDOWN_EXTRA",
    "PANDOC",
]
