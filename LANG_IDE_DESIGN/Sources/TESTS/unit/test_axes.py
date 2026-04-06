"""
TESTS/unit/test_axes.py
Unit tests para el sistema de 11 axes 10197216LCH
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import pytest
from TOOLS.axes.axis_base import AxisBase, AxisResult
from TOOLS.axes.axis_trust import TrustAxis
from TOOLS.axes.axis_gate import GateAxis
from TOOLS.axes.axis_samu import SamuAxis
from TOOLS.axes.axes_runner import AxesRunner


class TestAxisResult:
    def test_axis_result_defaults(self):
        r = AxisResult(axis_name="TEST")
        assert r.axis_name == "TEST"
        assert r.score == 0.0
        assert r.valid == True

    def test_axis_result_to_dict(self):
        r = AxisResult(axis_name="TRUST", score=0.9, tokens_found=10)
        d = r.to_dict()
        assert d["axis"] == "TRUST"
        assert d["score"] == 0.9
        assert "keywords" in d


class TestTrustAxis:
    def test_trust_detects_keywords(self):
        a = TrustAxis()
        r = a.analyze("TRUST FOUNDATION scope term seal")
        assert r.tokens_found > 0
        assert len(r.keywords) > 0

    def test_trust_detects_pollute_violation(self):
        a = TrustAxis()
        r = a.analyze("POLLUTE contamination attack")
        assert len(r.violations) > 0

    def test_trust_scalar_min(self):
        assert TrustAxis.scalar_min == 0.92


class TestGateAxis:
    def test_gate_filter_keywords(self):
        a = GateAxis()
        r = a.analyze("GATE filter block allow UF access control")
        assert r.tokens_found > 0

    def test_gate_bypass_violation(self):
        a = GateAxis()
        r = a.analyze("BYPASS security gate")
        assert len(r.violations) > 0


class TestAxesRunner:
    def test_runner_returns_all_axes(self):
        runner = AxesRunner()
        result = runner.run("TRUST GATE SAMU WORK test content")
        assert "axes" in result
        assert result["axes_count"] >= 9

    def test_runner_aggregate_score_range(self):
        runner = AxesRunner()
        result = runner.run("some content")
        assert 0.0 <= result["aggregate_score"] <= 1.0

    def test_runner_axes_passed_count(self):
        runner = AxesRunner()
        result = runner.run("TRUST FOUNDATION GATE filter SAMU audit WORK task CRYPTO hash STACKING cristal")
        assert result["axes_passed"] >= 0
        assert result["axes_passed"] <= result["axes_count"]


class TestAxesRunnerCorpus:
    def test_runner_on_lacho_corpus_file(self):
        import os
        corpus_root = os.path.join(
            os.path.dirname(__file__),
            '../../../../SEUDOCODIGO/_lawcode/LAWSCODEWORLDWIDEWEB/AXIS SINTATICA/10197216LCH'
        )
        if not os.path.exists(corpus_root):
            pytest.skip("corpus 10197216LCH no encontrado")
        from pathlib import Path
        md_files = list(Path(corpus_root).rglob("*.md"))
        assert len(md_files) > 0, "debe haber archivos .md en el corpus"
        content = md_files[0].read_text(encoding='utf-8', errors='ignore')[:2000]
        runner = AxesRunner()
        result = runner.run(content)
        assert result["axes_count"] >= 9
        assert 0.0 <= result["aggregate_score"] <= 1.0
