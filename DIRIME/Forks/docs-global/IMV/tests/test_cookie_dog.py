"""Tests 10197216CKKDG stdlib-only"""
import pytest
from api.cookie_dog import CookieDog, CookieSession, CookieToken

class TestCookieToken:
    def test_token_creation(self):
        import time
        token = CookieToken("tid", "sid", 0.0, time.time() + 3600.0)
        assert token.token_id == "tid"
        assert not token.is_expired()
        assert "token_id" in token.to_dict()

class TestCookieDog:
    def test_create_session(self):
        cd = CookieDog()
        session = cd.create_session("user_test")
        assert session.user_alias == "user_test"
        assert session.active is True

    def test_add_token(self):
        cd = CookieDog()
        session = cd.create_session("user_test")
        token = session.add_token()
        assert token.session_id == session.session_id
        assert not token.is_expired()

    def test_validate_token(self):
        cd = CookieDog()
        session = cd.create_session("user_test")
        token = session.add_token()
        assert cd.validate_token(token.token_id) is True

    def test_revoke_token(self):
        cd = CookieDog()
        session = cd.create_session("user_test")
        token = session.add_token()
        assert cd.revoke_token(token.token_id) is True
        assert cd.validate_token(token.token_id) is False

    def test_status(self):
        cd = CookieDog()
        status = cd.status()
        assert "component" in status
        assert status["component"] == "10197216CKKDG"
        assert "alias" in status

    def test_alias_protection(self):
        cd = CookieDog()
        session = cd.create_session("user_test")
        status = cd.status()
        # Verificar que no haya nombres internos
        status_str = str(status)
        assert "10197216LCH" not in status_str
        assert "10197216KLL" not in status_str

class TestCookieAPI:
    def test_cookie_create_session_async(self):
        import asyncio
        from api.notaria_router import cookie_create_session
        result = asyncio.run(cookie_create_session("test_user"))
        assert "session_id" in result
        assert "token_id" in result

    def test_cookie_status_async(self):
        import asyncio
        from api.notaria_router import cookie_status
        result = asyncio.run(cookie_status())
        assert "component" in result

    def test_cookie_validate_async(self):
        import asyncio
        from api.notaria_router import cookie_validate
        result = asyncio.run(cookie_validate("invalid_token"))
        assert "valid" in result
