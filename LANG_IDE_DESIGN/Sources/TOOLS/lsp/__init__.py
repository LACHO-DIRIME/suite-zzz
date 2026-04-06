"""
LANG_IDE TOOLS/lsp — LSP in-process, Phase 3
Sin subprocess, sin fork. Bajo RAM.
"""
try:
    from TOOLS.lsp.hover import HoverProvider
except ImportError:
    HoverProvider = None

try:
    from TOOLS.lsp.diagnostics import DiagnosticsProvider
except ImportError:
    DiagnosticsProvider = None

try:
    from TOOLS.lsp.completion import CompletionProvider
except ImportError:
    CompletionProvider = None

__all__ = ["HoverProvider", "DiagnosticsProvider", "CompletionProvider"]
