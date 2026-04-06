"""
SECURITY/auth/token_manager.py
Token manager for JWT/SAML/OAuth - 10197216CKKDG protocol integration
Primary source: COOKIE_DOG_API_Documentation.txt, COOKIE_DOG_Technical_Specifications.txt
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

class TokenType(Enum):
    """Token types"""
    ACCESS = "access"
    REFRESH = "refresh"
    ID_TOKEN = "id_token"
    SESSION = "session"
    API_KEY = "api_key"
    SERVICE = "service"

class TokenStatus(Enum):
    """Token status"""
    ACTIVE = "active"
    EXPIRED = "expired"
    REVOKED = "revoked"
    SUSPENDED = "suspended"
    PENDING = "pending"

class AuthProvider(Enum):
    """Authentication providers"""
    JWT = "jwt"
    OAUTH = "oauth"
    SAML = "saml"
    OAUTH2 = "oauth2"
    OPENID = "openid"

@dataclass
class TokenInfo:
    """Token information"""
    token_id: str
    token_type: TokenType
    provider: AuthProvider
    user_id: str
    client_id: str
    scopes: List[str]
    issued_at: datetime
    expires_at: datetime
    last_used: datetime
    status: TokenStatus
    metadata: Dict[str, Any]
    signature: str

@dataclass
class OAuthConfig:
    """OAuth configuration"""
    client_id: str
    client_secret: str
    redirect_uri: str
    scopes: List[str]
    authorization_url: str
    token_url: str
    userinfo_url: str
    provider: str

@dataclass
class SAMLConfig:
    """SAML configuration"""
    entity_id: str
    sso_url: str
    sls_url: str
    certificate: str
    private_key: str
    name_id_format: str
    attribute_mapping: Dict[str, str]

class TokenManager:
    """Token manager for JWT/SAML/OAuth with 10197216CKKDG protocol integration"""
    
    def __init__(self):
        self.tokens: Dict[str, TokenInfo] = {}
        self.refresh_tokens: Dict[str, str] = {}
        self.oauth_configs: Dict[str, OAuthConfig] = {}
        self.saml_configs: Dict[str, SAMLConfig] = {}
        self.jwt_secrets: Dict[str, str] = {}
        self.token_blacklist: List[str] = []
        self.session_tokens: Dict[str, str] = {}
        
        # Initialize token manager
        self._initialize_jwt_secrets()
        self._initialize_oauth_providers()
        self._initialize_saml_providers()
    
    def generate_jwt_token(self, user_id: str, client_id: str, scopes: List[str],
                         expires_in: int = 3600, token_type: TokenType = TokenType.ACCESS) -> Dict[str, Any]:
        """Generate JWT token"""
        token_id = self._generate_token_id()
        
        # Create token payload
        payload = {
            "jti": token_id,
            "sub": user_id,
            "aud": client_id,
            "iss": "cookie_dog_ide",
            "iat": int(time.time()),
            "exp": int(time.time()) + expires_in,
            "scope": " ".join(scopes),
            "type": token_type.value,
            "provider": AuthProvider.JWT.value,
            "protocol": "DOG_PROTOCOL_v1.0"
        }
        
        # Add user claims
        payload.update(self._get_user_claims(user_id))
        
        # Generate signature
        signature = self._sign_jwt_payload(payload)
        
        # Create token
        header = {"alg": "HS256", "typ": "JWT"}
        encoded_header = base64.urlsafe_b64encode(json.dumps(header).encode()).decode()
        encoded_payload = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode()
        
        token = f"{encoded_header}.{encoded_payload}.{signature}"
        
        # Store token info
        token_info = TokenInfo(
            token_id=token_id,
            token_type=token_type,
            provider=AuthProvider.JWT,
            user_id=user_id,
            client_id=client_id,
            scopes=scopes,
            issued_at=datetime.now(),
            expires_at=datetime.now() + timedelta(seconds=expires_in),
            last_used=datetime.now(),
            status=TokenStatus.ACTIVE,
            metadata={"protocol": "DOG_PROTOCOL_v1.0"},
            signature=signature
        )
        
        self.tokens[token_id] = token_info
        
        return {
            "token": token,
            "token_id": token_id,
            "token_type": token_type.value,
            "expires_in": expires_in,
            "expires_at": token_info.expires_at.isoformat(),
            "scopes": scopes,
            "provider": AuthProvider.JWT.value
        }
    
    def validate_jwt_token(self, token: str) -> Dict[str, Any]:
        """Validate JWT token"""
        try:
            # Decode token
            parts = token.split('.')
            if len(parts) != 3:
                return {"valid": False, "error": "Invalid token format"}
            
            header = json.loads(base64.urlsafe_b64decode(parts[0] + '==').decode())
            payload = json.loads(base64.urlsafe_b64decode(parts[1] + '==').decode())
            signature = parts[2]
            
            # Verify signature
            if not self._verify_jwt_signature(payload, signature):
                return {"valid": False, "error": "Invalid signature"}
            
            # Check if token is blacklisted
            token_id = payload.get("jti")
            if token_id in self.token_blacklist:
                return {"valid": False, "error": "Token is blacklisted"}
            
            # Check expiration
            if time.time() > payload.get("exp", 0):
                return {"valid": False, "error": "Token expired"}
            
            # Get token info
            token_info = self.tokens.get(token_id)
            if not token_info:
                return {"valid": False, "error": "Token not found"}
            
            # Check status
            if token_info.status != TokenStatus.ACTIVE:
                return {"valid": False, "error": f"Token status: {token_info.status.value}"}
            
            # Update last used
            token_info.last_used = datetime.now()
            
            return {
                "valid": True,
                "token_id": token_id,
                "user_id": payload["sub"],
                "client_id": payload["aud"],
                "scopes": payload["scope"].split(),
                "expires_at": datetime.fromtimestamp(payload["exp"]).isoformat(),
                "issued_at": datetime.fromtimestamp(payload["iat"]).isoformat(),
                "provider": payload["provider"],
                "protocol": payload.get("protocol", "DOG_PROTOCOL_v1.0")
            }
        
        except Exception as e:
            return {"valid": False, "error": f"Token validation failed: {str(e)}"}
    
    def refresh_jwt_token(self, refresh_token: str) -> Dict[str, Any]:
        """Refresh JWT token"""
        try:
            # Validate refresh token
            validation = self.validate_jwt_token(refresh_token)
            if not validation["valid"]:
                return {"error": "Invalid refresh token"}
            
            token_info = self.tokens.get(validation["token_id"])
            if not token_info or token_info.token_type != TokenType.REFRESH:
                return {"error": "Not a refresh token"}
            
            # Generate new access token
            new_token = self.generate_jwt_token(
                token_info.user_id,
                token_info.client_id,
                token_info.scopes,
                expires_in=3600,
                token_type=TokenType.ACCESS
            )
            
            # Revoke old refresh token
            self.revoke_token(validation["token_id"])
            
            return {
                "access_token": new_token["token"],
                "token_id": new_token["token_id"],
                "expires_in": new_token["expires_in"],
                "expires_at": new_token["expires_at"],
                "scopes": new_token["scopes"]
            }
        
        except Exception as e:
            return {"error": f"Token refresh failed: {str(e)}"}
    
    def initiate_oauth_flow(self, provider: str, client_id: str, 
                          redirect_uri: str, scopes: List[str]) -> Dict[str, Any]:
        """Initiate OAuth flow"""
        oauth_config = self.oauth_configs.get(provider)
        if not oauth_config:
            return {"error": f"OAuth provider {provider} not configured"}
        
        # Generate state parameter
        state = secrets.token_urlsafe(32)
        
        # Build authorization URL
        auth_params = {
            "response_type": "code",
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "scope": " ".join(scopes),
            "state": state
        }
        
        auth_url = f"{oauth_config.authorization_url}?{self._build_query_string(auth_params)}"
        
        return {
            "authorization_url": auth_url,
            "state": state,
            "provider": provider,
            "client_id": client_id,
            "scopes": scopes
        }
    
    def exchange_oauth_code(self, provider: str, code: str, state: str,
                         client_id: str, client_secret: str) -> Dict[str, Any]:
        """Exchange OAuth code for tokens"""
        oauth_config = self.oauth_configs.get(provider)
        if not oauth_config:
            return {"error": f"OAuth provider {provider} not configured"}
        
        # Exchange code for tokens
        token_data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": oauth_config.redirect_uri,
            "client_id": client_id,
            "client_secret": client_secret
        }
        
        # This would make actual HTTP request to OAuth provider
        # For now, simulate response
        mock_response = {
            "access_token": f"mock_access_token_{int(time.time())}",
            "refresh_token": f"mock_refresh_token_{int(time.time())}",
            "token_type": "Bearer",
            "expires_in": 3600,
            "scope": " ".join(oauth_config.scopes)
        }
        
        # Generate JWT tokens with OAuth data
        access_token = self.generate_jwt_token(
            "oauth_user",
            client_id,
            oauth_config.scopes,
            expires_in=mock_response["expires_in"]
        )
        
        refresh_token = self.generate_jwt_token(
            "oauth_user",
            client_id,
            oauth_config.scopes,
            expires_in=86400 * 30,  # 30 days
            token_type=TokenType.REFRESH
        )
        
        return {
            "access_token": access_token["token"],
            "refresh_token": refresh_token["token"],
            "token_type": mock_response["token_type"],
            "expires_in": mock_response["expires_in"],
            "scope": mock_response["scope"],
            "provider": provider
        }
    
    def create_saml_request(self, provider: str, saml_config: SAMLConfig) -> Dict[str, Any]:
        """Create SAML authentication request"""
        # Generate SAML request
        saml_request_id = f"_id_{int(time.time())}"
        timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
        
        saml_request = f"""<samlp:AuthnRequest xmlns:samlp="urn:oasis:names:tc:SAML:2.0:protocol"
                      ID="{saml_request_id}" Version="2.0"
                      IssueInstant="{timestamp}"
                      Destination="{saml_config.sso_url}"
                      AssertionConsumerServiceURL="{saml_config.sls_url}">
    <saml:Issuer xmlns:saml="urn:oasis:names:tc:SAML:2.0:assertion">
        {saml_config.entity_id}
    </saml:Issuer>
    <samlp:NameIDPolicy Format="{saml_config.name_id_format}"/>
</samlp:AuthnRequest>"""
        
        # Encode SAML request
        encoded_request = base64.b64encode(saml_request.encode()).decode()
        
        return {
            "saml_request": encoded_request,
            "request_id": saml_request_id,
            "provider": provider,
            "destination": saml_config.sso_url
        }
    
    def process_saml_response(self, saml_response: str, saml_config: SAMLConfig) -> Dict[str, Any]:
        """Process SAML response"""
        try:
            # Decode SAML response
            decoded_response = base64.b64decode(saml_response).decode()
            
            # Parse SAML response (simplified)
            # This would use proper SAML parsing library
            user_id = "saml_user"  # Extract from SAML response
            attributes = {}  # Extract attributes
            
            # Generate JWT tokens with SAML data
            scopes = ["read", "write"]  # Map from SAML attributes
            
            access_token = self.generate_jwt_token(
                user_id,
                "saml_client",
                scopes,
                expires_in=3600
            )
            
            return {
                "user_id": user_id,
                "attributes": attributes,
                "access_token": access_token["token"],
                "token_id": access_token["token_id"],
                "expires_in": access_token["expires_in"],
                "provider": AuthProvider.SAML.value
            }
        
        except Exception as e:
            return {"error": f"SAML response processing failed: {str(e)}"}
    
    def revoke_token(self, token_id: str) -> Dict[str, Any]:
        """Revoke token"""
        token_info = self.tokens.get(token_id)
        if not token_info:
            return {"error": "Token not found"}
        
        # Update token status
        token_info.status = TokenStatus.REVOKED
        
        # Add to blacklist
        self.token_blacklist.append(token_id)
        
        return {
            "token_id": token_id,
            "revoked_at": datetime.now().isoformat(),
            "status": TokenStatus.REVOKED.value
        }
    
    def get_token_info(self, token_id: str) -> Optional[Dict[str, Any]]:
        """Get token information"""
        token_info = self.tokens.get(token_id)
        if not token_info:
            return None
        
        return {
            "token_id": token_info.token_id,
            "token_type": token_info.token_type.value,
            "provider": token_info.provider.value,
            "user_id": token_info.user_id,
            "client_id": token_info.client_id,
            "scopes": token_info.scopes,
            "issued_at": token_info.issued_at.isoformat(),
            "expires_at": token_info.expires_at.isoformat(),
            "last_used": token_info.last_used.isoformat(),
            "status": token_info.status.value,
            "metadata": token_info.metadata
        }
    
    def cleanup_expired_tokens(self) -> Dict[str, Any]:
        """Clean up expired tokens"""
        current_time = datetime.now()
        expired_tokens = []
        
        for token_id, token_info in list(self.tokens.items()):
            if current_time > token_info.expires_at:
                expired_tokens.append(token_id)
                self.tokens.pop(token_id, None)
        
        return {
            "cleaned_tokens": len(expired_tokens),
            "expired_token_ids": expired_tokens,
            "cleaned_at": current_time.isoformat()
        }
    
    def _generate_token_id(self) -> str:
        """Generate unique token ID"""
        return f"token_{int(time.time())}_{secrets.token_hex(8)}"
    
    def _sign_jwt_payload(self, payload: Dict[str, Any]) -> str:
        """Sign JWT payload"""
        # Get secret key
        secret_key = self.jwt_secrets.get("jwt_secret")
        if not secret_key:
            secret_key = self._generate_jwt_secret()
            self.jwt_secrets["jwt_secret"] = secret_key
        
        # Create signature
        payload_string = json.dumps(payload, sort_keys=True)
        signature = hmac.new(
            secret_key.encode(),
            payload_string.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return signature
    
    def _verify_jwt_signature(self, payload: Dict[str, Any], signature: str) -> bool:
        """Verify JWT signature"""
        try:
            expected_signature = self._sign_jwt_payload(payload)
            return secrets.compare_digest(signature, expected_signature)
        except Exception:
            return False
    
    def _get_user_claims(self, user_id: str) -> Dict[str, Any]:
        """Get user claims for token"""
        # This would integrate with user database
        # For now, return basic claims
        return {
            "name": f"User {user_id}",
            "email": f"{user_id}@example.com",
            "roles": ["user"],
            "permissions": ["read", "write"]
        }
    
    def _build_query_string(self, params: Dict[str, str]) -> str:
        """Build query string from parameters"""
        return "&".join(f"{k}={v}" for k, v in params.items())
    
    def _generate_jwt_secret(self) -> str:
        """Generate JWT secret"""
        return secrets.token_urlsafe(64)
    
    def _initialize_jwt_secrets(self):
        """Initialize JWT secrets"""
        self.jwt_secrets = {
            "jwt_secret": secrets.token_urlsafe(64),
            "refresh_secret": secrets.token_urlsafe(64)
        }
    
    def _initialize_oauth_providers(self):
        """Initialize OAuth providers"""
        # Google OAuth
        self.oauth_configs["google"] = OAuthConfig(
            client_id="",
            client_secret="",
            redirect_uri="",
            scopes=["openid", "profile", "email"],
            authorization_url="https://accounts.google.com/o/oauth2/v2/auth",
            token_url="https://oauth2.googleapis.com/token",
            userinfo_url="https://www.googleapis.com/oauth2/v2/userinfo",
            provider="google"
        )
        
        # GitHub OAuth
        self.oauth_configs["github"] = OAuthConfig(
            client_id="",
            client_secret="",
            redirect_uri="",
            scopes=["user:email"],
            authorization_url="https://github.com/login/oauth/authorize",
            token_url="https://github.com/login/oauth/access_token",
            userinfo_url="https://api.github.com/user",
            provider="github"
        )
    
    def _initialize_saml_providers(self):
        """Initialize SAML providers"""
        # Example SAML provider
        self.saml_configs["example"] = SAMLConfig(
            entity_id="https://ide.example.com",
            sso_url="https://sso.example.com/sso",
            sls_url="https://ide.example.com/saml/acs",
            certificate="",
            private_key="",
            name_id_format="urn:oasis:names:tc:SAML:2.0:nameid-format:transient",
            attribute_mapping={
                "email": "email",
                "name": "name",
                "roles": "roles"
            }
        )
    
    def save_state(self, filepath: str):
        """Save token manager state"""
        state_data = {
            "tokens": {token_id: self._token_to_dict(token) for token_id, token in self.tokens.items()},
            "refresh_tokens": self.refresh_tokens,
            "oauth_configs": {provider: self._oauth_to_dict(config) for provider, config in self.oauth_configs.items()},
            "saml_configs": {provider: self._saml_to_dict(config) for provider, config in self.saml_configs.items()},
            "jwt_secrets": self.jwt_secrets,
            "token_blacklist": self.token_blacklist,
            "session_tokens": self.session_tokens,
            "saved_at": datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(state_data, f, indent=2, default=str)
    
    def load_state(self, filepath: str):
        """Load token manager state"""
        try:
            with open(filepath, 'r') as f:
                state_data = json.load(f)
            
            # Restore tokens
            for token_id, token_data in state_data.get("tokens", {}).items():
                token = self._dict_to_token(token_data)
                self.tokens[token_id] = token
            
            # Restore other data
            self.refresh_tokens = state_data.get("refresh_tokens", {})
            self.jwt_secrets = state_data.get("jwt_secrets", {})
            self.token_blacklist = state_data.get("token_blacklist", [])
            self.session_tokens = state_data.get("session_tokens", {})
            
            return True
        except Exception:
            return False
    
    def _token_to_dict(self, token: TokenInfo) -> Dict[str, Any]:
        """Convert token to dictionary"""
        return {
            "token_id": token.token_id,
            "token_type": token.token_type.value,
            "provider": token.provider.value,
            "user_id": token.user_id,
            "client_id": token.client_id,
            "scopes": token.scopes,
            "issued_at": token.issued_at.isoformat(),
            "expires_at": token.expires_at.isoformat(),
            "last_used": token.last_used.isoformat(),
            "status": token.status.value,
            "metadata": token.metadata,
            "signature": token.signature
        }
    
    def _dict_to_token(self, token_data: Dict[str, Any]) -> TokenInfo:
        """Convert dictionary to token"""
        return TokenInfo(
            token_id=token_data["token_id"],
            token_type=TokenType(token_data["token_type"]),
            provider=AuthProvider(token_data["provider"]),
            user_id=token_data["user_id"],
            client_id=token_data["client_id"],
            scopes=token_data["scopes"],
            issued_at=datetime.fromisoformat(token_data["issued_at"]),
            expires_at=datetime.fromisoformat(token_data["expires_at"]),
            last_used=datetime.fromisoformat(token_data["last_used"]),
            status=TokenStatus(token_data["status"]),
            metadata=token_data.get("metadata", {}),
            signature=token_data.get("signature", "")
        )
    
    def _oauth_to_dict(self, config: OAuthConfig) -> Dict[str, Any]:
        """Convert OAuth config to dictionary"""
        return {
            "client_id": config.client_id,
            "client_secret": config.client_secret,
            "redirect_uri": config.redirect_uri,
            "scopes": config.scopes,
            "authorization_url": config.authorization_url,
            "token_url": config.token_url,
            "userinfo_url": config.userinfo_url,
            "provider": config.provider
        }
    
    def _saml_to_dict(self, config: SAMLConfig) -> Dict[str, Any]:
        """Convert SAML config to dictionary"""
        return {
            "entity_id": config.entity_id,
            "sso_url": config.sso_url,
            "sls_url": config.sls_url,
            "certificate": config.certificate,
            "private_key": config.private_key,
            "name_id_format": config.name_id_format,
            "attribute_mapping": config.attribute_mapping
        }

# Export main class
__all__ = ['TokenManager', 'TokenInfo', 'OAuthConfig', 'SAMLConfig', 'TokenType', 'TokenStatus', 'AuthProvider']
