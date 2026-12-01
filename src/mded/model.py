"""Turn a flat markdown-it token stream into a small tree."""

from __future__ import annotations

from dataclasses import dataclass, field

from markdown_it.token import Token


@dataclass
class Node:
    """A block or inline token with its nested children."""

    token: Token
    children: list[Node] = field(default_factory=list)

    @property
    def type(self) -> str:
        return self.token.type

    @property
    def attrs(self) -> dict[str, str | int | float]:
        return dict(self.token.attrs or {})

    @property
    def attr_class(self) -> str:
        return str(self.token.attrGet("class") or "")

    def find(self, token_type: str) -> Node | None:
        for child in self.children:
            if child.type == token_type:
                return child
        return None

    def find_all(self, token_type: str) -> list[Node]:
        return [child for child in self.children if child.type == token_type]


def build_tree(tokens: list[Token]) -> Node:
    """Nest flat markdown-it tokens using their ``nesting`` levels."""
    root = Node(Token("root", "", 0))
    stack = [root]
    for token in tokens:
        if token.nesting == 1:
            node = Node(token)
            stack[-1].children.append(node)
            stack.append(node)
        elif token.nesting == -1:
            if len(stack) > 1:
                stack.pop()
        else:
            node = Node(token)
            if token.type == "inline" and token.children:
                node.children = build_tree(token.children).children
            stack[-1].children.append(node)
    return root


def plain_text(node: Node) -> str:
    """Flatten an inline node to readable text (for the table of contents)."""
    parts: list[str] = []
    _collect_text(node, parts)
    return " ".join("".join(parts).split())


def _collect_text(node: Node, parts: list[str]) -> None:
    for child in node.children:
        token_type = child.type
        if token_type == "text" or token_type == "code_inline" or token_type == "image":
            parts.append(child.token.content)
        elif token_type in ("softbreak", "hardbreak"):
            parts.append(" ")
        elif token_type == "html_inline":
            continue
        else:
            _collect_text(child, parts)


__all__ = ["Node", "build_tree", "plain_text"]
