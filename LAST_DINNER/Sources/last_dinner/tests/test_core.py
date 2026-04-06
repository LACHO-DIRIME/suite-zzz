"""Tests LAST_DINNER core — LOW RAM."""
import sys, os, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

class TestLDSession:
    def test_open_session(self):
        from last_dinner.core import LastDinner
        ld = LastDinner()
        s = ld.open_session("22887190JPB")
        assert s.id and s.user_alias == "22887190JPB"
        assert not s.is_sealed()

    def test_record_event(self):
        from last_dinner.core import LastDinner
        ld = LastDinner()
        s = ld.open_session("22887190JPB")
        e = ld.record_event(s.id, "TEST_EVENT", {"x": 1})
        assert e is not None
        assert s.event_count() == 1

    def test_seal(self):
        from last_dinner.core import LastDinner
        ld = LastDinner()
        s = ld.open_session("22887190JPB")
        ld.record_event(s.id, "E1")
        h = ld.seal(s.id)
        assert h is not None and len(h) == 64
        assert s.is_sealed()

    def test_no_events_after_seal(self):
        from last_dinner.core import LastDinner
        ld = LastDinner()
        s = ld.open_session("22887190JPB")
        ld.seal(s.id)
        result = ld.record_event(s.id, "BLOCKED")
        assert result is None

    def test_get_report(self):
        from last_dinner.core import LastDinner
        ld = LastDinner()
        s = ld.open_session("22887190JPB")
        ld.record_event(s.id, "EV_A")
        ld.seal(s.id)
        report = ld.get_report(s.id)
        assert report["component"] == "LSDNR_SOBERANO"
        assert len(report["events"]) == 1
        assert report["session"]["sealed"] == True

    def test_list_sessions_sealed(self):
        from last_dinner.core import LastDinner
        ld = LastDinner()
        s1 = ld.open_session("22887190JPB")
        s2 = ld.open_session("22887190JPB")
        ld.seal(s1.id)
        sealed = ld.list_sessions(only_sealed=True)
        assert len(sealed) == 1

    def test_status(self):
        from last_dinner.core import LastDinner
        ld = LastDinner()
        ld.open_session("22887190JPB")
        st = ld.status()
        assert st["total_sessions"] == 1
        assert st["component"] == "LSDNR_SOBERANO"

    def test_seal_hash_unique(self):
        from last_dinner.core import LastDinner
        ld = LastDinner()
        s1 = ld.open_session("22887190JPB")
        s2 = ld.open_session("22887190JPB")
        ld.record_event(s1.id, "EV")
        ld.record_event(s2.id, "EV")
        h1 = ld.seal(s1.id)
        h2 = ld.seal(s2.id)
        assert h1 != h2
