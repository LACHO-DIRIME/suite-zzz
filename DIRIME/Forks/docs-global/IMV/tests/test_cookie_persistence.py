"""Tests 10197216CKKDG persistence + revocation + audit — LOW RAM."""
import sys, os, time, tempfile, pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

class TestPersistence:
    def setup_method(self):
        """DB temporal por test — no comparte estado."""
        from api.cookie_dog.persistence import set_db_path, init_db
        self._tmp = tempfile.mktemp(suffix='.db')
        set_db_path(self._tmp)
        init_db()

    def teardown_method(self):
        if os.path.exists(self._tmp):
            os.unlink(self._tmp)

    def test_save_and_load_session(self):
        from api.cookie_dog.persistence import save_session, load_sessions
        save_session("s_test_001", "22887190JPB", time.time(), True)
        sessions = load_sessions()
        assert any(s["session_id"] == "s_test_001" for s in sessions)

    def test_save_and_load_token(self):
        from api.cookie_dog.persistence import save_session, save_token, load_tokens_for_session
        save_session("s_tok_001", "22887190JPB", time.time(), True)
        save_token("tok_p_001", "s_tok_001", time.time(), time.time()+3600)
        tokens = load_tokens_for_session("s_tok_001")
        assert len(tokens) == 1 and tokens[0]["valid"] == True

    def test_revoke_token_db(self):
        from api.cookie_dog.persistence import save_session, save_token, revoke_token_db, load_tokens_for_session
        save_session("s_rev_001", "22887190JPB", time.time(), True)
        save_token("tok_r_001", "s_rev_001", time.time(), time.time()+3600)
        revoke_token_db("tok_r_001")
        tokens = load_tokens_for_session("s_rev_001")
        assert tokens[0]["valid"] == False

    def test_audit_log(self):
        from api.cookie_dog.persistence import audit_log, get_audit_tail
        audit_log("SESSION_CREATE", "s_a_001", "", "test")
        audit_log("TOKEN_REVOKE", "s_a_001", "tok_001", "test")
        tail = get_audit_tail(5)
        assert len(tail) == 2

class TestRevocationList:
    def test_revoke_and_check(self):
        from api.cookie_dog.revocation import RevocationList
        rl = RevocationList()
        rl.revoke("tok_rv_001")
        assert rl.is_revoked("tok_rv_001") == True
        assert rl.is_revoked("tok_rv_999") == False

    def test_bulk_revoke(self):
        from api.cookie_dog.revocation import RevocationList
        rl = RevocationList()
        count = rl.bulk_revoke(["t1", "t2", "t3"])
        assert count == 3

    def test_snapshot(self):
        from api.cookie_dog.revocation import RevocationList
        rl = RevocationList()
        rl.revoke("snap_001", "reason_x")
        snap = rl.snapshot()
        assert len(snap) == 1 and snap[0]["reason"] == "reason_x"

class TestAuditTrail:
    def test_record_and_tail(self):
        from api.cookie_dog.audit import AuditTrail, AuditAction
        at = AuditTrail()
        at.record(AuditAction.SESSION_CREATE, session_id="s1")
        at.record(AuditAction.TOKEN_CREATE, token_id="t1")
        assert len(at.tail(10)) == 2

    def test_buffer_circular(self):
        from api.cookie_dog.audit import AuditTrail, AuditAction
        at = AuditTrail()
        for i in range(210):
            at.record(AuditAction.TOKEN_VALIDATE)
        assert len(at._entries) == 200

    def test_failures(self):
        from api.cookie_dog.audit import AuditTrail, AuditAction
        at = AuditTrail()
        at.record(AuditAction.TOKEN_VALIDATE, ok=True)
        at.record(AuditAction.TOKEN_VALIDATE, ok=False)
        assert len(at.failures()) == 1
