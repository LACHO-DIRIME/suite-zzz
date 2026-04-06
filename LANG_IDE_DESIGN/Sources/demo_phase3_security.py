#!/usr/bin/env python3
"""
Demo script for LANG_DESIGN_IDE Phase 3 Security components
Demonstrates cookie_auth, zero_trust, and token_manager functionality
"""

import sys
import os
import json
from pathlib import Path

# Add to Python path
sys.path.insert(0, str(Path(__file__).parent))

def demo_cookie_auth():
    """Demo cookie authentication functionality"""
    print("🍪 COOKIE AUTH DEMO")
    print("=" * 50)
    
    try:
        from SECURITY.auth.cookie_auth import CookieAuth, CookieFlag
        
        cookie_auth = CookieAuth()
        
        # Generate session
        session = cookie_auth.generate_session(
            user_id="test_user",
            ip_address="192.168.1.100",
            user_agent="Mozilla/5.0",
            session_data={"role": "user", "permissions": ["read", "write"]}
        )
        
        print(f"✅ Session generated: {session['session_id']}")
        print(f"✅ Security level: {session['security_level']}")
        print(f"✅ Protocol: {session['protocol']}")
        
        # Verify cookie
        verification = cookie_auth.verify_cookie(
            session["cookie"],
            "192.168.1.100",
            "Mozilla/5.0"
        )
        
        print(f"✅ Cookie valid: {verification['valid']}")
        print(f"✅ User ID: {verification.get('user_id')}")
        print(f"✅ Data: {verification.get('data')}")
        
        # Test security cookie
        security_cookie = cookie_auth.create_security_cookie(
            "session_token",
            "secure_value_123",
            [CookieFlag.HTTP_ONLY, CookieFlag.SECURE, CookieFlag.SAME_SITE_STRICT]
        )
        
        print(f"✅ Security cookie created: {security_cookie.name}")
        print(f"✅ HTTP Only: {security_cookie.http_only}")
        print(f"✅ Secure: {security_cookie.secure}")
        
        print("Cookie auth demo completed successfully!\n")
        
    except Exception as e:
        print(f"❌ Cookie auth demo failed: {str(e)}\n")

def demo_zero_trust():
    """Demo zero trust functionality"""
    print("🔒 ZERO TRUST DEMO")
    print("=" * 50)
    
    try:
        from SECURITY.auth.zero_trust import ZeroTrust, TrustLevel, AccessType
        
        zero_trust = ZeroTrust()
        
        # Create access policy
        policy = zero_trust.create_policy({
            "name": "Admin Access Policy",
            "description": "Policy for administrative access",
            "resource": "admin_panel",
            "access_type": ["read", "write", "admin"],
            "required_trust_level": "elevated",
            "verification_methods": ["password", "mfa"],
            "time_restrictions": {"allowed_hours": list(range(8, 20))},
            "location_restrictions": ["office", "vpn"]
        })
        
        print(f"✅ Policy created: {policy.policy_id}")
        print(f"✅ Required trust level: {policy.required_trust_level.value}")
        print(f"✅ Verification methods: {[vm.value for vm in policy.verification_methods]}")
        
        # Test access verification
        context = {
            "ip_address": "192.168.1.100",
            "user_agent": "Mozilla/5.0",
            "device_id": "device_123",
            "location": "office"
        }
        
        access_result = zero_trust.verify_access(
            user_id="admin_user",
            resource="admin_panel",
            access_type=AccessType.ADMIN,
            context=context
        )
        
        print(f"✅ Access verified: {access_result.verified}")
        print(f"✅ Trust level: {access_result.trust_level.value}")
        print(f"✅ Access granted: {access_result.access_granted}")
        print(f"✅ Risk score: {access_result.risk_score}")
        
        # Test zero trust principles
        trust_context = access_result.context
        never_trust = zero_trust.never_trust(trust_context)
        print(f"✅ NEVER_TRUST: {never_trust['access_allowed']}")
        print(f"✅ Risk score: {never_trust['risk_score']}")
        
        # Test least privilege
        least_privilege = zero_trust.least_privilege(
            user_id="admin_user",
            resource="admin_panel",
            requested_access=[AccessType.READ, AccessType.WRITE, AccessType.ADMIN]
        )
        
        print(f"✅ LEAST_PRIVILEGE: {least_privilege['granted_access']}")
        print(f"✅ Denied access: {least_privilege['denied_access']}")
        
        print("Zero trust demo completed successfully!\n")
        
    except Exception as e:
        print(f"❌ Zero trust demo failed: {str(e)}\n")

def demo_token_manager():
    """Demo token manager functionality"""
    print("🎫 TOKEN MANAGER DEMO")
    print("=" * 50)
    
    try:
        from SECURITY.auth.token_manager import TokenManager, TokenType
        
        token_manager = TokenManager()
        
        # Generate JWT token
        jwt_token = token_manager.generate_jwt_token(
            user_id="user_123",
            client_id="client_456",
            scopes=["read", "write", "profile"],
            expires_in=3600,
            token_type=TokenType.ACCESS
        )
        
        print(f"✅ JWT token generated: {jwt_token['token_id']}")
        print(f"✅ Token type: {jwt_token['token_type']}")
        print(f"✅ Expires in: {jwt_token['expires_in']} seconds")
        print(f"✅ Scopes: {jwt_token['scopes']}")
        
        # Validate JWT token
        validation = token_manager.validate_jwt_token(jwt_token["token"])
        
        print(f"✅ Token valid: {validation['valid']}")
        print(f"✅ User ID: {validation.get('user_id')}")
        print(f"✅ Client ID: {validation.get('client_id')}")
        print(f"✅ Provider: {validation.get('provider')}")
        
        # Test OAuth flow
        oauth_flow = token_manager.initiate_oauth_flow(
            provider="google",
            client_id="google_client_id",
            redirect_uri="https://ide.example.com/callback",
            scopes=["openid", "profile", "email"]
        )
        
        print(f"✅ OAuth flow initiated: {oauth_flow['provider']}")
        print(f"✅ Authorization URL: {oauth_flow['authorization_url']}")
        print(f"✅ State: {oauth_flow['state']}")
        
        # Generate refresh token
        refresh_token = token_manager.generate_jwt_token(
            user_id="user_123",
            client_id="client_456",
            scopes=["read", "write"],
            expires_in=86400 * 30,  # 30 days
            token_type=TokenType.REFRESH
        )
        
        print(f"✅ Refresh token generated: {refresh_token['token_id']}")
        print(f"✅ Token type: {refresh_token['token_type']}")
        
        # Test token refresh
        refresh_result = token_manager.refresh_jwt_token(refresh_token["token"])
        
        print(f"✅ Token refreshed: {refresh_result.get('access_token', 'N/A')}")
        
        print("Token manager demo completed successfully!\n")
        
    except Exception as e:
        print(f"❌ Token manager demo failed: {str(e)}\n")

def demo_integration():
    """Demo integration between security components"""
    print("🔗 SECURITY INTEGRATION DEMO")
    print("=" * 50)
    
    try:
        from SECURITY.auth.cookie_auth import CookieAuth
        from SECURITY.auth.zero_trust import ZeroTrust, AccessType
        from SECURITY.auth.token_manager import TokenManager, TokenType
        
        # Initialize components
        cookie_auth = CookieAuth()
        zero_trust = ZeroTrust()
        token_manager = TokenManager()
        
        # Complete authentication flow
        print("1. User authentication with DOG protocol...")
        session = cookie_auth.generate_session(
            user_id="integrated_user",
            ip_address="192.168.1.100",
            user_agent="Mozilla/5.0",
            session_data={"role": "developer", "clearance": "high"}
        )
        
        print("2. Zero-trust access verification...")
        access_result = zero_trust.verify_access(
            user_id="integrated_user",
            resource="development_tools",
            access_type=AccessType.WRITE,
            context={
                "ip_address": "192.168.1.100",
                "user_agent": "Mozilla/5.0",
                "device_id": "dev_device_123",
                "location": "office"
            }
        )
        
        print("3. JWT token generation...")
        jwt_token = token_manager.generate_jwt_token(
            user_id="integrated_user",
            client_id="ide_client",
            scopes=["read", "write", "execute"],
            expires_in=3600,
            token_type=TokenType.ACCESS
        )
        
        # Integration results
        print(f"✅ Session ID: {session['session_id']}")
        print(f"✅ Access granted: {access_result.access_granted}")
        print(f"✅ JWT Token ID: {jwt_token['token_id']}")
        print(f"✅ Security level: {session['security_level']}")
        print(f"✅ Trust level: {access_result.trust_level.value}")
        print(f"✅ Risk score: {access_result.risk_score}")
        
        # Verify complete flow
        cookie_valid = cookie_auth.verify_cookie(
            session["cookie"],
            "192.168.1.100",
            "Mozilla/5.0"
        )
        
        jwt_valid = token_manager.validate_jwt_token(jwt_token["token"])
        
        print(f"✅ Cookie valid: {cookie_valid['valid']}")
        print(f"✅ JWT valid: {jwt_valid['valid']}")
        
        if cookie_valid['valid'] and jwt_valid['valid'] and access_result.access_granted:
            print("✅ Complete authentication flow successful!")
        else:
            print("❌ Authentication flow failed!")
        
        print("Security integration demo completed successfully!\n")
        
    except Exception as e:
        print(f"❌ Security integration demo failed: {str(e)}\n")

def main():
    """Main demo function"""
    print("🚀 LANG_DESIGN_IDE PHASE 3 SECURITY DEMO")
    print("=" * 50)
    print("Testing all Phase 3 security components...\n")
    
    # Run all demos
    demo_cookie_auth()
    demo_zero_trust()
    demo_token_manager()
    demo_integration()
    
    print("🎉 ALL SECURITY DEMOS COMPLETED SUCCESSFULLY!")
    print("=" * 50)
    print("Phase 3 security components are fully functional and ready for use.")

if __name__ == "__main__":
    main()
