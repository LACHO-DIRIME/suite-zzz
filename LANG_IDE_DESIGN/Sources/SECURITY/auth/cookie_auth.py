"""
SECURITY/auth/cookie_auth.py
10197216CKKDG protocol core - Cookie-based authentication
Primary source: COOKIE_DOG_Security_Protocol.txt, COOKIE_DOG_API_Documentation.txt
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum
import time
import hashlib
import secrets
import json
import base64
import hmac
from datetime import datetime, timedelta

class CookieType(Enum):
    """Cookie types"""
    SESSION = "session"
    AUTHENTICATION = "authentication"
    PREFERENCE = "preference"
    SECURITY = "security"

class CookieFlag(Enum):
    """Cookie flags"""
    HTTP_ONLY = "HttpOnly"
    SECURE = "Secure"
    SAME_SITE_STRICT = "SameSite=Strict"
    SAME_SITE_LAX = "SameSite=Lax"
    SAME_SITE_NONE = "SameSite=None"

@dataclass
class CookieData:
    """Cookie data structure"""
    name: str
    value: str
    domain: str
    path: str
    expires: Optional[datetime]
    max_age: Optional[int]
    secure: bool
    http_only: bool
    same_site: Optional[str]
    flags: List[CookieFlag]
    created_at: datetime
    accessed_at: datetime

@dataclass
class SessionData:
    """Session data structure"""
    session_id: str
    user_id: str
    created_at: datetime
    last_accessed: datetime
    expires_at: datetime
    ip_address: str
    user_agent: str
    data: Dict[str, Any]
    security_level: str

class CookieAuth:
    """10197216CKKDG protocol core - Cookie-based authentication"""
    
    def __init__(self):
        self.cookies: Dict[str, CookieData] = {}
        self.sessions: Dict[str, SessionData] = {}
        self.security_policies: Dict[str, Any] = {}
        self.cookie_secrets: Dict[str, str] = {}
        self.session_timeout = 3600  # 1 hour
        self.max_cookie_size = 4096  # 4KB
        self.domain_whitelist: List[str] = []
        
        # Initialize security policies
        self._initialize_security_policies()
    
    def generate_session(self, user_id: str, ip_address: str, 
                       user_agent: str, session_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate a new session with DOG protocol"""
        session_id = self._generate_secure_session_id()
        
        # Create session data
        session = SessionData(
            session_id=session_id,
            user_id=user_id,
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            expires_at=datetime.now() + timedelta(seconds=self.session_timeout),
            ip_address=ip_address,
            user_agent=user_agent,
            data=session_data or {},
            security_level=self._calculate_security_level(user_id, ip_address)
        )
        
        self.sessions[session_id] = session
        
        # Generate cookie with DOG protocol
        cookie_data = self._generate_dog_cookie(session)
        
        return {
            "session_id": session_id,
            "cookie": cookie_data,
            "expires_at": session.expires_at.isoformat(),
            "security_level": session.security_level,
            "protocol": "DOG_PROTOCOL_v1.0"
        }
    
    def verify_cookie(self, cookie_value: str, ip_address: str, 
                    user_agent: str) -> Dict[str, Any]:
        """Verify cookie using DOG protocol"""
        try:
            # Decode cookie value
            decoded_data = self._decode_dog_cookie(cookie_value)
            
            if not decoded_data:
                return {
                    "valid": False,
                    "error": "Invalid cookie format",
                    "protocol": "DOG_PROTOCOL_v1.0"
                }
            
            session_id = decoded_data.get("session_id")
            if not session_id:
                return {
                    "valid": False,
                    "error": "No session ID in cookie",
                    "protocol": "DOG_PROTOCOL_v1.0"
                }
            
            # Get session
            session = self.sessions.get(session_id)
            if not session:
                return {
                    "valid": False,
                    "error": "Session not found",
                    "protocol": "DOG_PROTOCOL_v1.0"
                }
            
            # Verify session expiration
            if datetime.now() > session.expires_at:
                self.sessions.pop(session_id, None)
                return {
                    "valid": False,
                    "error": "Session expired",
                    "protocol": "DOG_PROTOCOL_v1.0"
                }
            
            # Verify IP address (if strict mode)
            if self.security_policies.get("strict_ip_check", False):
                if session.ip_address != ip_address:
                    return {
                        "valid": False,
                        "error": "IP address mismatch",
                        "protocol": "DOG_PROTOCOL_v1.0"
                    }
            
            # Verify user agent (if strict mode)
            if self.security_policies.get("strict_ua_check", False):
                if session.user_agent != user_agent:
                    return {
                        "valid": False,
                        "error": "User agent mismatch",
                        "protocol": "DOG_PROTOCOL_v1.0"
                    }
            
            # Update last accessed
            session.last_accessed = datetime.now()
            
            return {
                "valid": True,
                "session_id": session_id,
                "user_id": session.user_id,
                "security_level": session.security_level,
                "data": session.data,
                "protocol": "DOG_PROTOCOL_v1.0"
            }
        
        except Exception as e:
            return {
                "valid": False,
                "error": f"Cookie verification failed: {str(e)}",
                "protocol": "DOG_PROTOCOL_v1.0"
            }
    
    def validate_token(self, token: str, expected_type: str = "session") -> Dict[str, Any]:
        """Validate token using DOG protocol"""
        try:
            # Decode token
            decoded_token = self._decode_dog_token(token)
            
            if not decoded_token:
                return {
                    "valid": False,
                    "error": "Invalid token format",
                    "type": expected_type
                }
            
            # Verify token type
            if decoded_token.get("type") != expected_type:
                return {
                    "valid": False,
                    "error": f"Token type mismatch. Expected: {expected_type}",
                    "type": expected_type
                }
            
            # Verify token expiration
            expires_at = decoded_token.get("expires_at")
            if expires_at and datetime.now() > datetime.fromisoformat(expires_at):
                return {
                    "valid": False,
                    "error": "Token expired",
                    "type": expected_type
                }
            
            # Verify token signature
            if not self._verify_token_signature(decoded_token):
                return {
                    "valid": False,
                    "error": "Invalid token signature",
                    "type": expected_type
                }
            
            return {
                "valid": True,
                "data": decoded_token.get("data", {}),
                "type": expected_type,
                "expires_at": expires_at
            }
        
        except Exception as e:
            return {
                "valid": False,
                "error": f"Token validation failed: {str(e)}",
                "type": expected_type
            }
    
    def rotate_session(self, session_id: str) -> Dict[str, Any]:
        """Rotate session for security"""
        session = self.sessions.get(session_id)
        if not session:
            return {"error": "Session not found"}
        
        # Create new session with same data
        new_session = self.generate_session(
            session.user_id,
            session.ip_address,
            session.user_agent,
            session.data
        )
        
        # Remove old session
        self.sessions.pop(session_id, None)
        
        return {
            "old_session_id": session_id,
            "new_session_id": new_session["session_id"],
            "new_cookie": new_session["cookie"],
            "rotated_at": datetime.now().isoformat()
        }
    
    def revoke_session(self, session_id: str) -> Dict[str, Any]:
        """Revoke session"""
        session = self.sessions.get(session_id)
        if not session:
            return {"error": "Session not found"}
        
        # Remove session
        self.sessions.pop(session_id, None)
        
        return {
            "session_id": session_id,
            "revoked_at": datetime.now().isoformat(),
            "user_id": session.user_id
        }
    
    def create_security_cookie(self, name: str, value: str, 
                           security_flags: List[CookieFlag]) -> CookieData:
        """Create security cookie with DOG protocol"""
        cookie = CookieData(
            name=name,
            value=value,
            domain=self.security_policies.get("default_domain", ""),
            path=self.security_policies.get("default_path", "/"),
            expires=None,
            max_age=None,
            secure=CookieFlag.SECURE in security_flags,
            http_only=CookieFlag.HTTP_ONLY in security_flags,
            same_site=self._get_same_site_value(security_flags),
            flags=security_flags,
            created_at=datetime.now(),
            accessed_at=datetime.now()
        )
        
        self.cookies[name] = cookie
        return cookie
    
    def _generate_secure_session_id(self) -> str:
        """Generate secure session ID using DOG protocol"""
        timestamp = str(int(time.time()))
        random_bytes = secrets.token_bytes(32)
        session_data = f"{timestamp}:{random_bytes.hex()}"
        
        # Hash with DOG protocol
        session_id = hashlib.sha256(session_data.encode()).hexdigest()
        
        return session_id
    
    def _generate_dog_cookie(self, session: SessionData) -> str:
        """Generate DOG protocol cookie"""
        cookie_data = {
            "session_id": session.session_id,
            "user_id": session.user_id,
            "created_at": session.created_at.isoformat(),
            "expires_at": session.expires_at.isoformat(),
            "security_level": session.security_level,
            "protocol": "DOG_PROTOCOL_v1.0"
        }
        
        # Sign with DOG protocol
        signature = self._sign_dog_data(cookie_data)
        cookie_data["signature"] = signature
        
        # Encode cookie
        encoded_cookie = base64.urlsafe_b64encode(
            json.dumps(cookie_data).encode()
        ).decode()
        
        return encoded_cookie
    
    def _decode_dog_cookie(self, cookie_value: str) -> Optional[Dict[str, Any]]:
        """Decode DOG protocol cookie"""
        try:
            # Decode cookie
            decoded_bytes = base64.urlsafe_b64decode(cookie_value.encode())
            cookie_data = json.loads(decoded_bytes.decode())
            
            # Verify signature
            signature = cookie_data.pop("signature", None)
            if not signature:
                return None
            
            if not self._verify_dog_signature(cookie_data, signature):
                return None
            
            return cookie_data
        
        except Exception:
            return None
    
    def _decode_dog_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Decode DOG protocol token"""
        try:
            # Decode token
            decoded_bytes = base64.urlsafe_b64decode(token.encode())
            token_data = json.loads(decoded_bytes.decode())
            
            return token_data
        
        except Exception:
            return None
    
    def _sign_dog_data(self, data: Dict[str, Any]) -> str:
        """Sign data using DOG protocol"""
        # Get secret key
        secret_key = self.cookie_secrets.get("dog_secret")
        if not secret_key:
            secret_key = self._generate_dog_secret()
            self.cookie_secrets["dog_secret"] = secret_key
        
        # Create signature
        data_string = json.dumps(data, sort_keys=True)
        signature = hmac.new(
            secret_key.encode(),
            data_string.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return signature
    
    def _verify_dog_signature(self, data: Dict[str, Any], signature: str) -> bool:
        """Verify DOG protocol signature"""
        try:
            expected_signature = self._sign_dog_data(data)
            return secrets.compare_digest(signature, expected_signature)
        except Exception:
            return False
    
    def _verify_token_signature(self, token_data: Dict[str, Any]) -> bool:
        """Verify token signature"""
        signature = token_data.get("signature")
        if not signature:
            return False
        
        expected_signature = self._sign_dog_data(token_data)
        return secrets.compare_digest(signature, expected_signature)
    
    def _calculate_security_level(self, user_id: str, ip_address: str) -> str:
        """Calculate security level based on user and context"""
        # Simple security level calculation
        if ip_address.startswith("192.168.") or ip_address.startswith("10."):
            return "low"
        elif ip_address.startswith("172."):
            return "medium"
        else:
            return "high"
    
    def _get_same_site_value(self, flags: List[CookieFlag]) -> Optional[str]:
        """Get SameSite value from flags"""
        for flag in flags:
            if flag in [CookieFlag.SAME_SITE_STRICT, CookieFlag.SAME_SITE_LAX, CookieFlag.SAME_SITE_NONE]:
                return flag.value
        return None
    
    def _generate_dog_secret(self) -> str:
        """Generate DOG protocol secret"""
        return secrets.token_urlsafe(64)
    
    def _initialize_security_policies(self):
        """Initialize security policies"""
        self.security_policies = {
            "default_domain": "",
            "default_path": "/",
            "strict_ip_check": False,
            "strict_ua_check": False,
            "session_timeout": 3600,
            "max_cookie_size": 4096,
            "require_secure_cookies": True,
            "require_http_only": True,
            "same_site_policy": "Lax"
        }
    
    def set_security_policy(self, policy_name: str, value: Any):
        """Set security policy"""
        self.security_policies[policy_name] = value
    
    def get_active_sessions(self) -> List[Dict[str, Any]]:
        """Get all active sessions"""
        active_sessions = []
        current_time = datetime.now()
        
        for session_id, session in self.sessions.items():
            if current_time < session.expires_at:
                active_sessions.append({
                    "session_id": session_id,
                    "user_id": session.user_id,
                    "created_at": session.created_at.isoformat(),
                    "last_accessed": session.last_accessed.isoformat(),
                    "expires_at": session.expires_at.isoformat(),
                    "security_level": session.security_level
                })
        
        return active_sessions
    
    def cleanup_expired_sessions(self) -> Dict[str, Any]:
        """Clean up expired sessions"""
        current_time = datetime.now()
        expired_sessions = []
        
        for session_id, session in list(self.sessions.items()):
            if current_time > session.expires_at:
                expired_sessions.append(session_id)
                self.sessions.pop(session_id, None)
        
        return {
            "cleaned_sessions": len(expired_sessions),
            "expired_session_ids": expired_sessions,
            "cleaned_at": current_time.isoformat()
        }
    
    def get_cookie_header(self, cookie: CookieData) -> str:
        """Generate cookie header string"""
        header_parts = [
            f"{cookie.name}={cookie.value}",
            f"Path={cookie.path}",
            f"Domain={cookie.domain}"
        ]
        
        if cookie.expires:
            header_parts.append(f"Expires={cookie.expires.strftime('%a, %d %b %Y %H:%M:%S GMT')}")
        
        if cookie.max_age:
            header_parts.append(f"Max-Age={cookie.max_age}")
        
        if cookie.secure:
            header_parts.append("Secure")
        
        if cookie.http_only:
            header_parts.append("HttpOnly")
        
        if cookie.same_site:
            header_parts.append(cookie.same_site)
        
        return "; ".join(header_parts)
    
    def save_state(self, filepath: str):
        """Save authentication state"""
        state_data = {
            "cookies": {name: self._cookie_to_dict(cookie) for name, cookie in self.cookies.items()},
            "sessions": {session_id: self._session_to_dict(session) for session_id, session in self.sessions.items()},
            "security_policies": self.security_policies,
            "cookie_secrets": self.cookie_secrets,
            "saved_at": datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(state_data, f, indent=2, default=str)
    
    def load_state(self, filepath: str):
        """Load authentication state"""
        try:
            with open(filepath, 'r') as f:
                state_data = json.load(f)
            
            # Restore cookies
            for name, cookie_data in state_data.get("cookies", {}).items():
                cookie = self._dict_to_cookie(cookie_data)
                self.cookies[name] = cookie
            
            # Restore sessions
            for session_id, session_data in state_data.get("sessions", {}).items():
                session = self._dict_to_session(session_data)
                self.sessions[session_id] = session
            
            # Restore other data
            self.security_policies = state_data.get("security_policies", {})
            self.cookie_secrets = state_data.get("cookie_secrets", {})
            
            return True
        except Exception:
            return False
    
    def _cookie_to_dict(self, cookie: CookieData) -> Dict[str, Any]:
        """Convert cookie to dictionary"""
        return {
            "name": cookie.name,
            "value": cookie.value,
            "domain": cookie.domain,
            "path": cookie.path,
            "expires": cookie.expires.isoformat() if cookie.expires else None,
            "max_age": cookie.max_age,
            "secure": cookie.secure,
            "http_only": cookie.http_only,
            "same_site": cookie.same_site,
            "flags": [flag.value for flag in cookie.flags],
            "created_at": cookie.created_at.isoformat(),
            "accessed_at": cookie.accessed_at.isoformat()
        }
    
    def _dict_to_cookie(self, cookie_data: Dict[str, Any]) -> CookieData:
        """Convert dictionary to cookie"""
        return CookieData(
            name=cookie_data["name"],
            value=cookie_data["value"],
            domain=cookie_data["domain"],
            path=cookie_data["path"],
            expires=datetime.fromisoformat(cookie_data["expires"]) if cookie_data.get("expires") else None,
            max_age=cookie_data.get("max_age"),
            secure=cookie_data["secure"],
            http_only=cookie_data["http_only"],
            same_site=cookie_data.get("same_site"),
            flags=[CookieFlag(flag) for flag in cookie_data.get("flags", [])],
            created_at=datetime.fromisoformat(cookie_data["created_at"]),
            accessed_at=datetime.fromisoformat(cookie_data["accessed_at"])
        )
    
    def _session_to_dict(self, session: SessionData) -> Dict[str, Any]:
        """Convert session to dictionary"""
        return {
            "session_id": session.session_id,
            "user_id": session.user_id,
            "created_at": session.created_at.isoformat(),
            "last_accessed": session.last_accessed.isoformat(),
            "expires_at": session.expires_at.isoformat(),
            "ip_address": session.ip_address,
            "user_agent": session.user_agent,
            "data": session.data,
            "security_level": session.security_level
        }
    
    def _dict_to_session(self, session_data: Dict[str, Any]) -> SessionData:
        """Convert dictionary to session"""
        return SessionData(
            session_id=session_data["session_id"],
            user_id=session_data["user_id"],
            created_at=datetime.fromisoformat(session_data["created_at"]),
            last_accessed=datetime.fromisoformat(session_data["last_accessed"]),
            expires_at=datetime.fromisoformat(session_data["expires_at"]),
            ip_address=session_data["ip_address"],
            user_agent=session_data["user_agent"],
            data=session_data.get("data", {}),
            security_level=session_data["security_level"]
        )

# Export main class
__all__ = ['CookieAuth', 'CookieData', 'SessionData', 'CookieType', 'CookieFlag']
