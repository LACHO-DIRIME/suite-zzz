"""LANG_DESIGN_IDE — CORE/parser/ast.py — AST node utilities."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional, Iterator


@dataclass
class ASTNode:
    type: str
    value: Optional[str] = None
    children: list["ASTNode"] = field(default_factory=list)
    line: int = 0
    col: int = 0
    lang: str = "GENERIC"

    def is_leaf(self) -> bool:
        return len(self.children) == 0

    def to_dict(self) -> dict:
        d: dict = {"type": self.type, "value": self.value,
                   "line": self.line, "col": self.col, "lang": self.lang}
        if self.children:
            d["children"] = [c.to_dict() for c in self.children]
        return d

    def pretty_print(self, indent: int = 0) -> str:
        prefix = "  " * indent
        val = f" = '{self.value}'" if self.value else ""
        lines = [f"{prefix}{self.type}{val}"]
        for child in self.children:
            lines.append(child.pretty_print(indent + 1))
        return "\n".join(lines)

    def walk(self) -> Iterator["ASTNode"]:
        yield self
        for child in self.children:
            yield from child.walk()

    def search(self, node_type: str) -> list["ASTNode"]:
        return [n for n in self.walk() if n.type == node_type]
