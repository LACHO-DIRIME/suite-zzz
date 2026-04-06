"""Tests SupabaseClientLite — mock mode, LOW RAM."""
import sys, os, asyncio, pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

def run(coro):
    return asyncio.run(coro)

class TestSupabaseClientMock:
    def setup_method(self):
        from db.supabase_client import reset_client, SupabaseClientLite
        reset_client()
        self.c = SupabaseClientLite()  # mock mode

    def test_is_mock(self):
        assert self.c.mock == True

    def test_insert_and_select(self):
        row = run(self.c.insert("test_table", {"name": "10197210DRM", "val": 42}))
        assert "id" in row
        rows = run(self.c.select("test_table"))
        assert len(rows) == 1

    def test_health_mock(self):
        h = run(self.c.health())
        assert h["status"] == "mock"

    def test_singleton(self):
        from db.supabase_client import get_client, reset_client
        reset_client()
        c1 = get_client()
        c2 = get_client()
        assert c1 is c2

    def test_select_limit(self):
        for i in range(10):
            run(self.c.insert("metrics", {"i": i}))
        rows = run(self.c.select("metrics", limit=3))
        assert len(rows) == 3

    def test_upsert_mock(self):
        row = run(self.c.upsert("metrics", {"s": 0.90, "source": "test"}))
        assert row is not None

    def test_status(self):
        s = self.c.status()
        assert s["component"] == "SUPABASE_LITE"
        assert s["mode"] == "mock"
