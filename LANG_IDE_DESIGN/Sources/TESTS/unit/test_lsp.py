"""Tests LANG_IDE LSP Phase 3 — in-process, LOW RAM."""
import sys, os, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

LACHO_OK    = "TRUST FOUNDATION =><= .. ok .. x"
LACHO_BAD   = "TRUST FOUNDATION =><= sin separador"
LACHO_MULTI = "TRUST GATE SAMU STACKING CRYPTO WORK SOCIAL ACTIVITY METHOD"

class TestHoverProvider:
    def test_hover_trust(self):
        from TOOLS.lsp.hover import HoverProvider
        h = HoverProvider()
        result = h.hover_word("TRUST")
        assert result is not None
        assert "TRUST" in result

    def test_hover_gate(self):
        from TOOLS.lsp.hover import HoverProvider
        h = HoverProvider()
        result = h.hover_word("GATE")
        assert result is not None

    def test_hover_unknown(self):
        from TOOLS.lsp.hover import HoverProvider
        h = HoverProvider()
        result = h.hover_word("XYZUNKNOWN123")
        assert result is None

    def test_hover_in_sentence(self):
        from TOOLS.lsp.hover import HoverProvider
        h = HoverProvider()
        pos = LACHO_OK.index("TRUST")
        result = h.hover(LACHO_OK, 0, pos)
        assert result is not None
        assert result.range is not None

    def test_list_keywords(self):
        from TOOLS.lsp.hover import HoverProvider
        h = HoverProvider()
        kws = h.list_keywords()
        assert len(kws) >= 10

class TestDiagnosticsProvider:
    def test_valid_sentence_no_warnings(self):
        from TOOLS.lsp.diagnostics import DiagnosticsProvider
        dp = DiagnosticsProvider()
        diags = dp.diagnose(LACHO_OK)
        assert len(diags) == 0

    def test_missing_separator(self):
        from TOOLS.lsp.diagnostics import DiagnosticsProvider
        dp = DiagnosticsProvider()
        diags = dp.diagnose(LACHO_BAD)
        assert len(diags) > 0
        codes = [d.to_dict()["code"] for d in diags]
        assert "LACHO_MISSING_SEP" in codes

    def test_no_errors_on_valid(self):
        from TOOLS.lsp.diagnostics import DiagnosticsProvider
        dp = DiagnosticsProvider()
        assert dp.has_errors(LACHO_OK) == False

    def test_count_by_severity(self):
        from TOOLS.lsp.diagnostics import DiagnosticsProvider
        dp = DiagnosticsProvider()
        counts = dp.count_by_severity(LACHO_BAD)
        assert counts["warnings"] > 0

class TestCompletionProvider:
    def test_global_completions(self):
        from TOOLS.lsp.completion import CompletionProvider
        cp = CompletionProvider()
        items = cp.complete_word("")
        assert "TRUST" in items

    def test_trust_context(self):
        from TOOLS.lsp.completion import CompletionProvider
        cp = CompletionProvider()
        items = cp.complete("TRUST ")
        labels = [c.label for c in items]
        assert "FOUNDATION" in labels

    def test_prefix_filter(self):
        from TOOLS.lsp.completion import CompletionProvider
        cp = CompletionProvider()
        items = cp.complete("TR")
        labels = [c.label for c in items]
        assert any("TRUST" in l for l in labels)

class TestLspServerLite:
    def test_hover(self):
        from TOOLS.lsp.lsp_server_lite import LspServerLite
        lsp = LspServerLite()
        result = lsp.textDocument_hover(LACHO_OK, 0, 0)
        assert result is not None

    def test_diagnostics_valid(self):
        from TOOLS.lsp.lsp_server_lite import LspServerLite
        lsp = LspServerLite()
        diags = lsp.textDocument_diagnostics(LACHO_OK)
        assert len(diags) == 0

    def test_diagnostics_invalid(self):
        from TOOLS.lsp.lsp_server_lite import LspServerLite
        lsp = LspServerLite()
        diags = lsp.textDocument_diagnostics(LACHO_BAD)
        assert len(diags) > 0

    def test_completion(self):
        from TOOLS.lsp.lsp_server_lite import LspServerLite
        lsp = LspServerLite()
        items = lsp.textDocument_completion("TRUST ")
        assert len(items) > 0

    def test_status_lazy(self):
        from TOOLS.lsp.lsp_server_lite import LspServerLite
        lsp = LspServerLite()
        s = lsp.status()
        # Sin usar ningún provider aún
        assert s["providers"]["hover"] == False
        # Usar hover
        lsp.textDocument_hover("TRUST", 0, 0)
        s2 = lsp.status()
        assert s2["providers"]["hover"] == True
