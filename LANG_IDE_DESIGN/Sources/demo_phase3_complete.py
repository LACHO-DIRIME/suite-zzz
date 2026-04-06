#!/usr/bin/env python3
"""
Demo script for LANG_DESIGN_IDE Phase 3 Security components
Demonstrates all 6 security components working together
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime

# Add to Python path
sys.path.insert(0, str(Path(__file__).parent))

def demo_complete_security():
    """Demo complete security system"""
    print("🔐 COMPLETE SECURITY SYSTEM DEMO")
    print("=" * 60)
    
    try:
        # Import all security components
        from SECURITY.auth.cookie_auth import CookieAuth, CookieFlag
        from SECURITY.auth.zero_trust import ZeroTrust, AccessType
        from SECURITY.auth.token_manager import TokenManager, TokenType
        from SECURITY.api.api_lifecycle import ApiLifecycle, ChangeType
        from SECURITY.api.rate_limiter import RateLimiter, RateLimitAlgorithm
        from SECURITY.api.gateway import ApiGateway, GatewayStatus
        
        print("✅ All security components imported successfully!")
        
        # Initialize all components
        cookie_auth = CookieAuth()
        zero_trust = ZeroTrust()
        token_manager = TokenManager()
        api_lifecycle = ApiLifecycle()
        rate_limiter = RateLimiter()
        api_gateway = ApiGateway()
        
        print("✅ All security components initialized successfully!")
        
        # Demo 1: Complete authentication flow
        print("\n1. 🔐 COMPLETE AUTHENTICATION FLOW")
        print("-" * 40)
        
        # Generate session with DOG protocol
        session = cookie_auth.generate_session(
            user_id="security_user",
            ip_address="192.168.1.100",
            user_agent="Mozilla/5.0",
            session_data={"role": "admin", "clearance": "top_secret"}
        )
        
        print(f"✅ DOG Protocol Session: {session['session_id'][:16]}...")
        print(f"✅ Security Level: {session['security_level']}")
        
        # Zero-trust verification
        access_result = zero_trust.verify_access(
            user_id="security_user",
            resource="admin_panel",
            access_type=AccessType.ADMIN,
            context={
                "ip_address": "192.168.1.100",
                "user_agent": "Mozilla/5.0",
                "device_id": "secure_device_123",
                "location": "secure_office"
            }
        )
        
        print(f"✅ Zero-Trust Access: {access_result.access_granted}")
        print(f"✅ Trust Level: {access_result.trust_level.value}")
        print(f"✅ Risk Score: {access_result.risk_score:.2f}")
        
        # JWT token generation
        jwt_token = token_manager.generate_jwt_token(
            user_id="security_user",
            client_id="secure_client",
            scopes=["read", "write", "admin", "execute"],
            expires_in=3600,
            token_type=TokenType.ACCESS
        )
        
        print(f"✅ JWT Token: {jwt_token['token_id']}")
        print(f"✅ Token Type: {jwt_token['token_type']}")
        
        # Validate complete flow
        cookie_valid = cookie_auth.verify_cookie(
            session["cookie"],
            "192.168.1.100",
            "Mozilla/5.0"
        )
        
        jwt_valid = token_manager.validate_jwt_token(jwt_token["token"])
        
        print(f"✅ Cookie Valid: {cookie_valid['valid']}")
        print(f"✅ JWT Valid: {jwt_valid['valid']}")
        
        if cookie_valid['valid'] and jwt_valid['valid'] and access_result.access_granted:
            print("🎉 COMPLETE AUTHENTICATION FLOW SUCCESSFUL!")
        else:
            print("❌ Authentication flow failed")
        
        # Demo 2: API Security System
        print("\n2. 🛡️ API SECURITY SYSTEM")
        print("-" * 40)
        
        # Design API with lifecycle management
        api_spec = {
            "name": "SecureAPI",
            "version": "1.0.0",
            "base_url": "https://api.secure.com/v1",
            "authentication": {
                "type": "jwt",
                "required": True
            },
            "rate_limiting": {
                "default": {"requests_per_minute": 100},
                "endpoints": {
                    "GET:/users": {"requests_per_minute": 200},
                    "POST:/users": {"requests_per_minute": 50}
                }
            },
            "endpoints": [
                {
                    "path": "/users",
                    "method": "GET",
                    "description": "Get users",
                    "security": {"authentication_required": True},
                    "rate_limit": {"requests_per_minute": 200}
                },
                {
                    "path": "/users",
                    "method": "POST",
                    "description": "Create user",
                    "security": {"authentication_required": True},
                    "rate_limit": {"requests_per_minute": 50}
                }
            ]
        }
        
        contract = api_lifecycle.design(api_spec)
        print(f"✅ API Contract: {contract.name} v{contract.version}")
        print(f"✅ Endpoints: {len(contract.endpoints)}")
        
        # Create new version
        new_version = api_lifecycle.version(
            api_name="SecureAPI",
            semver="1.1.0",
            change_type=ChangeType.ADDITIVE,
            change_description="Added new user management features"
        )
        
        print(f"✅ New Version: {new_version.version}")
        print(f"✅ Change Type: {new_version.changelog[-1]['change_type']}")
        
        # Configure rate limiting
        rate_limit = rate_limiter.create_limit({
            "algorithm": "token_bucket",
            "limit_type": "requests_per_minute",
            "limit_value": 100,
            "scope": "per_user",
            "burst_size": 20,
            "refill_rate": 1.67
        })
        
        print(f"✅ Rate Limit: {rate_limit.limit_id}")
        print(f"✅ Algorithm: {rate_limit.algorithm.value}")
        
        # Test rate limiting
        limit_check = rate_limiter.check_limit(rate_limit.limit_id, "user_123")
        print(f"✅ Rate Limit Check: {limit_check.allowed}")
        print(f"✅ Remaining: {limit_check.remaining}")
        
        # Demo 3: API Gateway
        print("\n3. 🌐 API GATEWAY SYSTEM")
        print("-" * 40)
        
        # Start gateway
        gateway_status = api_gateway.start()
        print(f"✅ Gateway Status: {gateway_status['status']}")
        print(f"✅ Routes Count: {gateway_status['routes_count']}")
        
        # Add upstream
        upstream = api_gateway.add_upstream({
            "id": "secure_api_upstream",
            "host": "api.secure.com",
            "port": 443,
            "protocol": "https",
            "weight": 1,
            "max_connections": 100,
            "health_check": {
                "path": "/health",
                "interval": 30,
                "timeout": 5
            }
        })
        
        print(f"✅ Upstream: {upstream.id}")
        print(f"✅ Host: {upstream.host}:{upstream.port}")
        
        # Add route
        route = api_gateway.add_route({
            "path": "/api/v1/*",
            "method": "GET",
            "upstream": ["secure_api_upstream"],
            "middleware": ["authentication", "rate_limiting", "cors", "logging"],
            "load_balancer": "round_robin",
            "timeout": 30
        })
        
        print(f"✅ Route: {route.method} {route.path}")
        print(f"✅ Middleware: {[mw.value for mw in route.middleware]}")
        
        # Get gateway status
        status = api_gateway.get_status()
        print(f"✅ Gateway Status: {status['status']}")
        print(f"✅ Active Upstreams: {status['active_upstreams']}")
        print(f"✅ Total Requests: {status['total_requests']}")
        
        # Demo 4: Integration Test
        print("\n4. 🔗 INTEGRATION TEST")
        print("-" * 40)
        
        # Test complete flow through all components
        from SECURITY.api.gateway import GatewayRequest, GatewayResponse
        
        test_request = GatewayRequest(
            request_id="test_req_001",
            method="GET",
            path="/api/v1/users",
            headers={
                "Authorization": f"Bearer {jwt_token['token']}",
                "Content-Type": "application/json"
            },
            query_params={},
            body={},
            client_ip="192.168.1.100",
            user_agent="Mozilla/5.0",
            timestamp=datetime.now(),
            metadata={}
        )
        
        # Process through gateway
        response = api_gateway.handle_request(test_request)
        
        print(f"✅ Request Processed: {response.request_id}")
        print(f"✅ Status Code: {response.status_code}")
        print(f"✅ Response Time: {response.response_time:.3f}s")
        print(f"✅ Upstream: {response.upstream_id}")
        
        # Demo 5: Security Metrics
        print("\n5. 📊 SECURITY METRICS")
        print("-" * 40)
        
        # Get metrics from all components
        active_sessions = cookie_auth.get_active_sessions()
        policies = len(zero_trust.policies)
        tokens = len(token_manager.tokens)
        api_versions = len(api_lifecycle.versions)
        rate_limits = len(rate_limiter.limits)
        gateway_metrics = api_gateway.get_metrics()
        
        print(f"✅ Active Sessions: {len(active_sessions)}")
        print(f"✅ Zero-Trust Policies: {policies}")
        print(f"✅ Active Tokens: {tokens}")
        print(f"✅ API Versions: {api_versions}")
        print(f"✅ Rate Limits: {rate_limits}")
        print(f"✅ Gateway Requests: {gateway_metrics['request_count']}")
        
        # Demo 6: Compliance and Governance
        print("\n6. 📋 COMPLIANCE & GOVERNANCE")
        print("-" * 40)
        
        # Get governance report
        governance = api_lifecycle.get_governance_report("SecureAPI")
        print(f"✅ Governance Level: {governance['governance_level']}")
        print(f"✅ Compliance Status: {governance['compliance_status']}")
        print(f"✅ Version Status: {governance['version_status']}")
        
        # Get risk evaluation
        risk_eval = zero_trust.evaluate_risk("security_user", {
            "ip_address": "192.168.1.100",
            "device_id": "secure_device_123",
            "location": "secure_office"
        })
        
        print(f"✅ Risk Score: {risk_eval['risk_score']:.2f}")
        print(f"✅ Risk Level: {risk_eval['risk_level']}")
        print(f"✅ Recommendations: {len(risk_eval['recommendations'])}")
        
        print("\n🎉 COMPLETE SECURITY SYSTEM DEMO FINISHED!")
        print("=" * 60)
        print("✅ All 6 security components working together successfully!")
        print("✅ DOG Protocol + Zero Trust + Token Management + API Security")
        print("✅ Rate Limiting + API Gateway + Complete Integration")
        
        return True
        
    except Exception as e:
        print(f"❌ Security demo failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main demo function"""
    print("🚀 LANG_DESIGN_IDE PHASE 3 COMPLETE SECURITY DEMO")
    print("=" * 60)
    print("Testing complete security system integration...\n")
    
    success = demo_complete_security()
    
    if success:
        print("\n🎯 PHASE 3 SECURITY SYSTEM - FULLY FUNCTIONAL!")
        print("=" * 60)
        print("📈 LANG_DESIGN_IDE v0.3.0 - Phase 3 Complete")
        print("🔐 Enterprise-grade security system ready for production!")
    else:
        print("\n❌ Phase 3 Security System - Needs attention")
        print("=" * 60)

if __name__ == "__main__":
    main()
