"""Tests LAST_DINNER theater — LOW RAM."""
import sys, os, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

class TestLDTheaterRunner:
    def setup_method(self):
        from last_dinner.core import LastDinner
        self.ld = LastDinner()
        self.session = self.ld.open_session("22887190JPB")

    def test_run_sequence_valid(self):
        from last_dinner.theater import LDTheaterRunner
        runner = LDTheaterRunner(self.ld)
        result = runner.run_sequence(self.session.id, "TRUST FOUNDATION =><= .. ok .. x")
        assert result["valid"] == True
        assert result["score"] >= 0.75

    def test_run_sequence_invalid(self):
        from last_dinner.theater import LDTheaterRunner
        runner = LDTheaterRunner(self.ld)
        result = runner.run_sequence(self.session.id, "INCOMPLETE LINE")
        assert result["valid"] == False

    def test_run_batch(self):
        from last_dinner.theater import LDTheaterRunner
        runner = LDTheaterRunner(self.ld)
        results = runner.run_batch(self.session.id)
        assert len(results) == 5
        assert sum(1 for r in results if r["valid"]) >= 4

    def test_summary(self):
        from last_dinner.theater import LDTheaterRunner
        runner = LDTheaterRunner(self.ld)
        runner.run_batch(self.session.id)
        s = runner.get_summary()
        assert s["total"] == 5
        assert "avg_score" in s

    def test_events_recorded_in_session(self):
        from last_dinner.theater import LDTheaterRunner
        runner = LDTheaterRunner(self.ld)
        runner.run_batch(self.session.id)
        assert self.session.event_count() == 5
