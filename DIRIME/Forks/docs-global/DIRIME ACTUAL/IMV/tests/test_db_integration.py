"""Tests integración DB — mock mode, LOW RAM."""
import sys, os, asyncio, pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

def run(coro):
    return asyncio.run(coro)

class TestScalarRepo:
    def setup_method(self):
        from db.supabase_client import reset_client
        reset_client()

    def test_save_scalar(self):
        from db.scalar_repo import save_scalar
        row = run(save_scalar(0.85, "test"))
        assert "id" in row

    def test_get_recent_scalars(self):
        from db.scalar_repo import save_scalar, get_recent_scalars
        run(save_scalar(0.85, "t1"))
        run(save_scalar(0.90, "t2"))
        rows = run(get_recent_scalars(10))
        assert len(rows) == 2

    def test_health_db_mock(self):
        from db.scalar_repo import health_db
        h = run(health_db())
        assert h["status"] == "mock"

class TestAuditRepo:
    def setup_method(self):
        from db.supabase_client import reset_client
        reset_client()

    def test_save_audit(self):
        from db.audit_repo import save_audit_entry
        row = run(save_audit_entry("TEST_ACTION", session_id="s1", ok=True))
        assert "id" in row

    def test_get_recent_audit(self):
        from db.audit_repo import save_audit_entry, get_recent_audit
        run(save_audit_entry("A1"))
        run(save_audit_entry("A2"))
        rows = run(get_recent_audit(5))
        assert len(rows) == 2

class TestRoutesSprint2:
    def test_db_health_endpoint(self):
        from db.supabase_client import reset_client
        reset_client()
        from api.notaria_router import db_health
        result = run(db_health())
        assert "status" in result

    def test_scalar_history_endpoint(self):
        from db.supabase_client import reset_client
        reset_client()
        from api.notaria_router import scalar_s_history
        result = run(scalar_s_history(limit=5))
        assert "count" in result and "metrics" in result
