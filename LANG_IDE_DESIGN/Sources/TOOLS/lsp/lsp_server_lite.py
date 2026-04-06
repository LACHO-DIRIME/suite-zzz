"""
TOOLS/lsp/lsp_server_lite.py — Coordinator LSP in-process.
No levanta servidor TCP/socket. Usado directamente desde tests e IDE plugin.
Sprint 2: hover + diagnostics + completion básica.
"""
from typing import Optional, List
from TOOLS.lsp.lsp_types import HoverResult, Diagnostic, CompletionItem
from TOOLS.lsp.hover import HoverProvider
from TOOLS.lsp.diagnostics import DiagnosticsProvider
from TOOLS.lsp.completion import CompletionProvider

class LspServerLite:
    """
    Coordinator LSP in-process.
    Instanciar una vez por sesión de edición.
    Bajo RAM: lazy init de providers.
    """
    def __init__(self):
        self._hover: Optional[HoverProvider] = None
        self._diagnostics: Optional[DiagnosticsProvider] = None
        self._completion: Optional[CompletionProvider] = None

    def _get_hover(self) -> HoverProvider:
        if self._hover is None:
            self._hover = HoverProvider()
        return self._hover

    def _get_diag(self) -> DiagnosticsProvider:
        if self._diagnostics is None:
            self._diagnostics = DiagnosticsProvider()
        return self._diagnostics

    def _get_completion(self) -> CompletionProvider:
        if self._completion is None:
            self._completion = CompletionProvider()
        return self._completion

    def textDocument_hover(self, text: str, line: int = 0, character: int = 0) -> Optional[dict]:
        result = self._get_hover().hover(text, line, character)
        return result.to_dict() if result else None

    def textDocument_diagnostics(self, text: str) -> List[dict]:
        return [d.to_dict() for d in self._get_diag().diagnose(text)]

    def textDocument_completion(self, line: str, character: int = None) -> List[dict]:
        return [c.to_dict() for c in self._get_completion().complete(line, character)]

    def status(self) -> dict:
        return {
            "component": "LSP_SERVER_LITE",
            "mode": "in_process",
            "providers": {
                "hover":       self._hover is not None,
                "diagnostics": self._diagnostics is not None,
                "completion":  self._completion is not None,
            }
        }
