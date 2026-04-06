"""
TOOLS/lsp/lsp_types.py — Tipos LSP mínimos. stdlib-only.
Compatibles con Language Server Protocol spec (subset).
"""
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import IntEnum

class DiagnosticSeverity(IntEnum):
    ERROR       = 1
    WARNING     = 2
    INFORMATION = 3
    HINT        = 4

@dataclass
class Position:
    line: int        # 0-indexed
    character: int   # 0-indexed

@dataclass
class Range:
    start: Position
    end: Position

    def to_dict(self) -> dict:
        return {"start": {"line": self.start.line, "character": self.start.character},
                "end":   {"line": self.end.line,   "character": self.end.character}}

@dataclass
class Diagnostic:
    range: Range
    message: str
    severity: DiagnosticSeverity = DiagnosticSeverity.WARNING
    source: str = "LANG_IDE"
    code: str = ""

    def to_dict(self) -> dict:
        return {"range": self.range.to_dict(), "message": self.message,
                "severity": int(self.severity), "source": self.source,
                "code": self.code}

@dataclass
class HoverResult:
    contents: str
    range: Optional[Range] = None

    def to_dict(self) -> dict:
        d = {"contents": self.contents}
        if self.range:
            d["range"] = self.range.to_dict()
        return d

@dataclass
class CompletionItem:
    label: str
    kind: int = 1          # Text
    detail: str = ""
    documentation: str = ""
    insert_text: str = ""

    def to_dict(self) -> dict:
        return {"label": self.label, "kind": self.kind,
                "detail": self.detail, "documentation": self.documentation,
                "insertText": self.insert_text or self.label}
