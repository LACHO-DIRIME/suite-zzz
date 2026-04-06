"""Tests LAST_DINNER protocol — LOW RAM."""
import sys, os, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

class TestLDProtocolAutonomous:
    def test_handshake_accepted(self):
        from last_dinner.protocol import LDProtocol
        p = LDProtocol()
        result = p.handshake("tok_001", "ld_001")
        assert result["accepted"] == True
        assert result["mode"] == "autonomous"

    def test_revoke_autonomous(self):
        from last_dinner.protocol import LDProtocol
        p = LDProtocol()
        result = p.revoke_on_seal("tok_001", "ld_001")
        assert result == True

    def test_get_handshake(self):
        from last_dinner.protocol import LDProtocol
        p = LDProtocol()
        p.handshake("tok_002", "ld_002")
        h = p.get_handshake("ld_002")
        assert h is not None
        assert h["token_id"] == "tok_002"

    def test_status(self):
        from last_dinner.protocol import LDProtocol
        p = LDProtocol()
        p.handshake("tok_003", "ld_003")
        st = p.status()
        assert st["handshakes"] == 1
        assert st["accepted"] == 1
