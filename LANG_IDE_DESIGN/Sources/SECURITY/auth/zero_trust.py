"""
SECURITY/auth/zero_trust.py
Zero trust model implementation - NEVER_TRUST ∩ ALWAYS_VERIFY ∩ LEAST_PRIVILEGE
Primary source: COOKIE_DOG_Security_Protocol.txt
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum
import time
import hashlib
import secrets
import json
from datetime import datetime, timedelta

class TrustLevel(Enum):
    """Trust levels for zero-trust model"""
    UNTRUSTED = "untrusted"
    MINIMAL = "minimal"
    STANDARD = "standard"
    ELEVATED = "elevated"
    PRIVILEGED = "privileged"

class AccessType(Enum):
    """Access types"""
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    DELETE = "delete"
    ADMIN = "admin"

class VerificationMethod(Enum):
    """Verification methods"""
    PASSWORD = "password"
    MFA = "mfa"
    BIOMETRIC = "biometric"
    CERTIFICATE = "certificate"
    TOKEN = "token"
    CONTEXTUAL = "contextual"

@dataclass
class TrustContext:
    """Trust context for zero-trust evaluation"""
    user_id: str
    session_id: str
    ip_address: str
    user_agent: str
    device_id: str
    location: str
    time_of_access: datetime
    risk_score: float
    previous_accesses: List[datetime]
    device_trust: float
    location_trust: float

@dataclass
class AccessPolicy:
    """Access policy definition"""
    policy_id: str
    name: str
    description: str
    resource: str
    access_type: List[AccessType]
    required_trust_level: TrustLevel
    verification_methods: List[VerificationMethod]
    conditions: Dict[str, Any]
    time_restrictions: Dict[str, Any]
    location_restrictions: List[str]
    device_restrictions: List[str]

@dataclass
class VerificationResult:
    """Verification result"""
    verified: bool
    trust_level: TrustLevel
    access_granted: bool
    verification_methods_used: List[VerificationMethod]
    risk_score: float
    reasons: List[str]
    expires_at: datetime
    context: TrustContext

class ZeroTrust:
    """Zero trust model implementation - NEVER_TRUST ∩ ALWAYS_VERIFY ∩ LEAST_PRIVILEGE"""
    
    def __init__(self):
        self.policies: Dict[str, AccessPolicy] = {}
        self.trust_contexts: Dict[str, TrustContext] = {}
        self.verification_results: Dict[str, VerificationResult] = []
        self.risk_factors: Dict[str, Any] = {}
        self.device_profiles: Dict[str, Any] = {}
        self.location_profiles: Dict[str, Any] = {}
        self.anomaly_detection: Dict[str, Any] = {}
        
        # Initialize zero-trust policies
        self._initialize_zero_trust_policies()
        self._initialize_risk_factors()
    
    def verify_access(self, user_id: str, resource: str, access_type: AccessType,
                    context: Dict[str, Any]) -> VerificationResult:
        """Verify access using zero-trust model"""
        # Create trust context
        trust_context = self._create_trust_context(user_id, context)
        
        # Get applicable policies
        applicable_policies = self._get_applicable_policies(resource, access_type)
        
        if not applicable_policies:
            return VerificationResult(
                verified=False,
                trust_level=TrustLevel.UNTRUSTED,
                access_granted=False,
                verification_methods_used=[],
                risk_score=1.0,
                reasons=["No applicable policy found"],
                expires_at=datetime.now() + timedelta(minutes=5),
                context=trust_context
            )
        
        # Evaluate each policy
        best_result = None
        highest_trust = TrustLevel.UNTRUSTED
        
        for policy in applicable_policies:
            result = self._evaluate_policy(policy, trust_context, access_type)
            
            if result.verified and result.trust_level.value > highest_trust.value:
                best_result = result
                highest_trust = result.trust_level
        
        if best_result:
            # Store verification result
            self.verification_results.append(best_result)
            
            # Update trust context
            self.trust_contexts[trust_context.session_id] = trust_context
            
            return best_result
        else:
            return VerificationResult(
                verified=False,
                trust_level=TrustLevel.UNTRUSTED,
                access_granted=False,
                verification_methods_used=[],
                risk_score=trust_context.risk_score,
                reasons=["No policy granted access"],
                expires_at=datetime.now() + timedelta(minutes=5),
                context=trust_context
            )
    
    def always_verify(self, user_id: str, verification_data: Dict[str, Any]) -> Dict[str, Any]:
        """ALWAYS_VERIFY - Continuous verification"""
        verification_methods = []
        verification_results = {}
        
        # Password verification
        if "password" in verification_data:
            password_result = self._verify_password(user_id, verification_data["password"])
            verification_results["password"] = password_result
            if password_result["verified"]:
                verification_methods.append(VerificationMethod.PASSWORD)
        
        # MFA verification
        if "mfa_code" in verification_data:
            mfa_result = self._verify_mfa(user_id, verification_data["mfa_code"])
            verification_results["mfa"] = mfa_result
            if mfa_result["verified"]:
                verification_methods.append(VerificationMethod.MFA)
        
        # Biometric verification
        if "biometric_data" in verification_data:
            bio_result = self._verify_biometric(user_id, verification_data["biometric_data"])
            verification_results["biometric"] = bio_result
            if bio_result["verified"]:
                verification_methods.append(VerificationMethod.BIOMETRIC)
        
        # Certificate verification
        if "certificate" in verification_data:
            cert_result = self._verify_certificate(user_id, verification_data["certificate"])
            verification_results["certificate"] = cert_result
            if cert_result["verified"]:
                verification_methods.append(VerificationMethod.CERTIFICATE)
        
        # Token verification
        if "token" in verification_data:
            token_result = self._verify_token(user_id, verification_data["token"])
            verification_results["token"] = token_result
            if token_result["verified"]:
                verification_methods.append(VerificationMethod.TOKEN)
        
        # Contextual verification
        if "context" in verification_data:
            context_result = self._verify_context(user_id, verification_data["context"])
            verification_results["contextual"] = context_result
            if context_result["verified"]:
                verification_methods.append(VerificationMethod.CONTEXTUAL)
        
        return {
            "user_id": user_id,
            "verified": any(result["verified"] for result in verification_results.values()),
            "verification_methods": verification_methods,
            "verification_results": verification_results,
            "timestamp": datetime.now().isoformat()
        }
    
    def least_privilege(self, user_id: str, resource: str, requested_access: List[AccessType]) -> Dict[str, Any]:
        """LEAST_PRIVILEGE - Grant minimum necessary access"""
        # Get user's current access levels
        user_access = self._get_user_access(user_id, resource)
        
        # Apply least privilege principle
        granted_access = []
        denied_access = []
        
        for access_type in requested_access:
            if access_type in user_access:
                # Check if user has sufficient trust level
                if self._has_sufficient_trust(user_id, access_type):
                    granted_access.append(access_type)
                else:
                    denied_access.append(access_type)
            else:
                denied_access.append(access_type)
        
        return {
            "user_id": user_id,
            "resource": resource,
            "requested_access": [access_type.value for access_type in requested_access],
            "granted_access": [access_type.value for access_type in granted_access],
            "denied_access": [access_type.value for access_type in denied_access],
            "principle": "LEAST_PRIVILEGE",
            "timestamp": datetime.now().isoformat()
        }
    
    def never_trust(self, context: TrustContext) -> Dict[str, Any]:
        """NEVER_TRUST - Assume no implicit trust"""
        # Calculate risk score
        risk_score = self._calculate_risk_score(context)
        
        # Determine if access should be allowed
        trust_required = self._get_required_trust_level(context)
        current_trust = self._get_current_trust_level(context)
        
        access_allowed = current_trust.value >= trust_required.value and risk_score < 0.7
        
        return {
            "context_id": context.session_id,
            "risk_score": risk_score,
            "trust_required": trust_required.value,
            "current_trust": current_trust.value,
            "access_allowed": access_allowed,
            "principle": "NEVER_TRUST",
            "additional_verification_needed": risk_score > 0.5,
            "timestamp": datetime.now().isoformat()
        }
    
    def create_policy(self, policy_data: Dict[str, Any]) -> AccessPolicy:
        """Create new access policy"""
        policy = AccessPolicy(
            policy_id=policy_data.get("policy_id", f"policy_{int(time.time())}"),
            name=policy_data.get("name", "Unnamed Policy"),
            description=policy_data.get("description", ""),
            resource=policy_data.get("resource", ""),
            access_type=[AccessType(at) for at in policy_data.get("access_type", [])],
            required_trust_level=TrustLevel(policy_data.get("required_trust_level", "standard")),
            verification_methods=[VerificationMethod(vm) for vm in policy_data.get("verification_methods", [])],
            conditions=policy_data.get("conditions", {}),
            time_restrictions=policy_data.get("time_restrictions", {}),
            location_restrictions=policy_data.get("location_restrictions", []),
            device_restrictions=policy_data.get("device_restrictions", [])
        )
        
        self.policies[policy.policy_id] = policy
        return policy
    
    def evaluate_risk(self, user_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate risk for access request"""
        trust_context = self._create_trust_context(user_id, context)
        
        # Calculate various risk factors
        risk_factors = {
            "ip_risk": self._calculate_ip_risk(trust_context.ip_address),
            "device_risk": self._calculate_device_risk(trust_context.device_id),
            "location_risk": self._calculate_location_risk(trust_context.location),
            "time_risk": self._calculate_time_risk(trust_context.time_of_access),
            "behavioral_risk": self._calculate_behavioral_risk(trust_context)
        }
        
        # Calculate overall risk score
        overall_risk = self._calculate_overall_risk(risk_factors)
        
        return {
            "user_id": user_id,
            "risk_score": overall_risk,
            "risk_factors": risk_factors,
            "risk_level": self._get_risk_level(overall_risk),
            "recommendations": self._get_risk_recommendations(risk_factors),
            "timestamp": datetime.now().isoformat()
        }
    
    def _create_trust_context(self, user_id: str, context: Dict[str, Any]) -> TrustContext:
        """Create trust context from request context"""
        return TrustContext(
            user_id=user_id,
            session_id=context.get("session_id", f"session_{int(time.time())}"),
            ip_address=context.get("ip_address", "unknown"),
            user_agent=context.get("user_agent", "unknown"),
            device_id=context.get("device_id", "unknown"),
            location=context.get("location", "unknown"),
            time_of_access=datetime.now(),
            risk_score=0.0,
            previous_accesses=self._get_previous_accesses(user_id),
            device_trust=self._get_device_trust(context.get("device_id", "unknown")),
            location_trust=self._get_location_trust(context.get("location", "unknown"))
        )
    
    def _get_applicable_policies(self, resource: str, access_type: AccessType) -> List[AccessPolicy]:
        """Get policies applicable to resource and access type"""
        applicable = []
        
        for policy in self.policies.values():
            if policy.resource == resource and access_type in policy.access_type:
                applicable.append(policy)
        
        return applicable
    
    def _evaluate_policy(self, policy: AccessPolicy, context: TrustContext, 
                        access_type: AccessType) -> VerificationResult:
        """Evaluate single policy against context"""
        # Check trust level requirement
        current_trust = self._get_current_trust_level(context)
        if current_trust.value < policy.required_trust_level.value:
            return VerificationResult(
                verified=False,
                trust_level=current_trust,
                access_granted=False,
                verification_methods_used=[],
                risk_score=context.risk_score,
                reasons=["Insufficient trust level"],
                expires_at=datetime.now() + timedelta(minutes=5),
                context=context
            )
        
        # Check time restrictions
        if not self._check_time_restrictions(policy.time_restrictions, context.time_of_access):
            return VerificationResult(
                verified=False,
                trust_level=current_trust,
                access_granted=False,
                verification_methods_used=[],
                risk_score=context.risk_score,
                reasons=["Time restriction violation"],
                expires_at=datetime.now() + timedelta(minutes=5),
                context=context
            )
        
        # Check location restrictions
        if not self._check_location_restrictions(policy.location_restrictions, context.location):
            return VerificationResult(
                verified=False,
                trust_level=current_trust,
                access_granted=False,
                verification_methods_used=[],
                risk_score=context.risk_score,
                reasons=["Location restriction violation"],
                expires_at=datetime.now() + timedelta(minutes=5),
                context=context
            )
        
        # Check device restrictions
        if not self._check_device_restrictions(policy.device_restrictions, context.device_id):
            return VerificationResult(
                verified=False,
                trust_level=current_trust,
                access_granted=False,
                verification_methods_used=[],
                risk_score=context.risk_score,
                reasons=["Device restriction violation"],
                expires_at=datetime.now() + timedelta(minutes=5),
                context=context
            )
        
        # Check conditions
        if not self._check_conditions(policy.conditions, context):
            return VerificationResult(
                verified=False,
                trust_level=current_trust,
                access_granted=False,
                verification_methods_used=[],
                risk_score=context.risk_score,
                reasons=["Condition violation"],
                expires_at=datetime.now() + timedelta(minutes=5),
                context=context
            )
        
        return VerificationResult(
            verified=True,
            trust_level=current_trust,
            access_granted=True,
            verification_methods_used=policy.verification_methods,
            risk_score=context.risk_score,
            reasons=[],
            expires_at=datetime.now() + timedelta(hours=1),
            context=context
        )
    
    def _verify_password(self, user_id: str, password: str) -> Dict[str, Any]:
        """Verify password"""
        # This would integrate with user database
        # For now, simple verification
        return {
            "verified": len(password) >= 8,
            "method": "password",
            "timestamp": datetime.now().isoformat()
        }
    
    def _verify_mfa(self, user_id: str, mfa_code: str) -> Dict[str, Any]:
        """Verify MFA code"""
        # This would integrate with MFA service
        # For now, simple verification
        return {
            "verified": len(mfa_code) == 6 and mfa_code.isdigit(),
            "method": "mfa",
            "timestamp": datetime.now().isoformat()
        }
    
    def _verify_biometric(self, user_id: str, biometric_data: str) -> Dict[str, Any]:
        """Verify biometric data"""
        # This would integrate with biometric service
        # For now, simple verification
        return {
            "verified": len(biometric_data) > 0,
            "method": "biometric",
            "timestamp": datetime.now().isoformat()
        }
    
    def _verify_certificate(self, user_id: str, certificate: str) -> Dict[str, Any]:
        """Verify certificate"""
        # This would integrate with certificate authority
        # For now, simple verification
        return {
            "verified": "BEGIN CERTIFICATE" in certificate,
            "method": "certificate",
            "timestamp": datetime.now().isoformat()
        }
    
    def _verify_token(self, user_id: str, token: str) -> Dict[str, Any]:
        """Verify token"""
        # This would integrate with token service
        # For now, simple verification
        return {
            "verified": len(token) > 10,
            "method": "token",
            "timestamp": datetime.now().isoformat()
        }
    
    def _verify_context(self, user_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Verify contextual factors"""
        # This would analyze various contextual factors
        # For now, simple verification
        return {
            "verified": True,
            "method": "contextual",
            "timestamp": datetime.now().isoformat()
        }
    
    def _calculate_risk_score(self, context: TrustContext) -> float:
        """Calculate risk score for context"""
        risk_score = 0.0
        
        # IP risk
        if context.ip_address.startswith("192.168.") or context.ip_address.startswith("10."):
            risk_score += 0.1  # Internal IP
        else:
            risk_score += 0.3  # External IP
        
        # Device risk
        if context.device_trust < 0.5:
            risk_score += 0.4
        
        # Location risk
        if context.location_trust < 0.5:
            risk_score += 0.3
        
        # Time risk
        current_hour = context.time_of_access.hour
        if current_hour < 6 or current_hour > 22:
            risk_score += 0.2  # Unusual hours
        
        # Behavioral risk
        if len(context.previous_accesses) > 0:
            last_access = context.previous_accesses[-1]
            time_diff = (context.time_of_access - last_access).total_seconds()
            if time_diff < 60:  # Very frequent access
                risk_score += 0.2
        
        return min(risk_score, 1.0)
    
    def _calculate_ip_risk(self, ip_address: str) -> float:
        """Calculate IP-based risk"""
        if ip_address.startswith("192.168.") or ip_address.startswith("10."):
            return 0.1  # Low risk for internal
        elif ip_address.startswith("172."):
            return 0.2  # Medium risk for private
        else:
            return 0.4  # Higher risk for external
    
    def _calculate_device_risk(self, device_id: str) -> float:
        """Calculate device-based risk"""
        device_profile = self.device_profiles.get(device_id, {})
        return device_profile.get("risk_score", 0.5)
    
    def _calculate_location_risk(self, location: str) -> float:
        """Calculate location-based risk"""
        location_profile = self.location_profiles.get(location, {})
        return location_profile.get("risk_score", 0.5)
    
    def _calculate_time_risk(self, access_time: datetime) -> float:
        """Calculate time-based risk"""
        hour = access_time.hour
        if 6 <= hour <= 22:
            return 0.1  # Normal hours
        else:
            return 0.3  # Unusual hours
    
    def _calculate_behavioral_risk(self, context: TrustContext) -> float:
        """Calculate behavioral risk"""
        if not context.previous_accesses:
            return 0.0  # No history
        
        # Check for unusual patterns
        recent_accesses = [access for access in context.previous_accesses 
                          if (context.time_of_access - access).total_seconds() < 86400]
        
        if len(recent_accesses) > 100:
            return 0.4  # High frequency
        elif len(recent_accesses) > 50:
            return 0.2  # Medium frequency
        else:
            return 0.1  # Normal frequency
    
    def _calculate_overall_risk(self, risk_factors: Dict[str, float]) -> float:
        """Calculate overall risk score"""
        weights = {
            "ip_risk": 0.3,
            "device_risk": 0.2,
            "location_risk": 0.2,
            "time_risk": 0.15,
            "behavioral_risk": 0.15
        }
        
        overall_risk = sum(risk_factors[factor] * weight 
                           for factor, weight in weights.items())
        
        return min(overall_risk, 1.0)
    
    def _get_risk_level(self, risk_score: float) -> str:
        """Get risk level from score"""
        if risk_score < 0.3:
            return "low"
        elif risk_score < 0.6:
            return "medium"
        elif risk_score < 0.8:
            return "high"
        else:
            return "critical"
    
    def _get_risk_recommendations(self, risk_factors: Dict[str, float]) -> List[str]:
        """Get risk mitigation recommendations"""
        recommendations = []
        
        if risk_factors["ip_risk"] > 0.3:
            recommendations.append("Require additional verification for external IP addresses")
        
        if risk_factors["device_risk"] > 0.3:
            recommendations.append("Require device registration or MFA")
        
        if risk_factors["location_risk"] > 0.3:
            recommendations.append("Require location verification")
        
        if risk_factors["time_risk"] > 0.3:
            recommendations.append("Require additional verification during unusual hours")
        
        if risk_factors["behavioral_risk"] > 0.3:
            recommendations.append("Monitor for unusual access patterns")
        
        return recommendations
    
    def _get_current_trust_level(self, context: TrustContext) -> TrustLevel:
        """Get current trust level for context"""
        # Calculate trust based on various factors
        trust_score = (context.device_trust + context.location_trust) / 2
        
        if trust_score < 0.3:
            return TrustLevel.UNTRUSTED
        elif trust_score < 0.5:
            return TrustLevel.MINIMAL
        elif trust_score < 0.7:
            return TrustLevel.STANDARD
        elif trust_score < 0.9:
            return TrustLevel.ELEVATED
        else:
            return TrustLevel.PRIVILEGED
    
    def _get_required_trust_level(self, context: TrustContext) -> TrustLevel:
        """Get required trust level for context"""
        # This would be based on resource sensitivity
        # For now, return standard
        return TrustLevel.STANDARD
    
    def _has_sufficient_trust(self, user_id: str, access_type: AccessType) -> bool:
        """Check if user has sufficient trust for access type"""
        # This would check user's trust level against requirements
        # For now, return True for basic access types
        return access_type in [AccessType.READ, AccessType.WRITE]
    
    def _get_user_access(self, user_id: str, resource: str) -> List[AccessType]:
        """Get user's current access levels for resource"""
        # This would integrate with user management system
        # For now, return basic access
        return [AccessType.READ, AccessType.WRITE]
    
    def _get_previous_accesses(self, user_id: str) -> List[datetime]:
        """Get user's previous access times"""
        # This would integrate with access logs
        # For now, return empty list
        return []
    
    def _get_device_trust(self, device_id: str) -> float:
        """Get device trust score"""
        device_profile = self.device_profiles.get(device_id, {})
        return device_profile.get("trust_score", 0.5)
    
    def _get_location_trust(self, location: str) -> float:
        """Get location trust score"""
        location_profile = self.location_profiles.get(location, {})
        return location_profile.get("trust_score", 0.5)
    
    def _check_time_restrictions(self, restrictions: Dict[str, Any], access_time: datetime) -> bool:
        """Check time restrictions"""
        if not restrictions:
            return True
        
        # Check allowed hours
        allowed_hours = restrictions.get("allowed_hours")
        if allowed_hours:
            current_hour = access_time.hour
            if current_hour not in allowed_hours:
                return False
        
        # Check allowed days
        allowed_days = restrictions.get("allowed_days")
        if allowed_days:
            current_day = access_time.weekday()
            if current_day not in allowed_days:
                return False
        
        return True
    
    def _check_location_restrictions(self, restrictions: List[str], location: str) -> bool:
        """Check location restrictions"""
        if not restrictions:
            return True
        
        return location in restrictions
    
    def _check_device_restrictions(self, restrictions: List[str], device_id: str) -> bool:
        """Check device restrictions"""
        if not restrictions:
            return True
        
        return device_id in restrictions
    
    def _check_conditions(self, conditions: Dict[str, Any], context: TrustContext) -> bool:
        """Check custom conditions"""
        if not conditions:
            return True
        
        # This would evaluate custom conditions
        # For now, return True
        return True
    
    def _initialize_zero_trust_policies(self):
        """Initialize default zero-trust policies"""
        # Basic read policy
        self.create_policy({
            "name": "Basic Read Access",
            "description": "Basic read access to resources",
            "resource": "basic_resource",
            "access_type": ["read"],
            "required_trust_level": "minimal",
            "verification_methods": ["password"],
            "conditions": {},
            "time_restrictions": {"allowed_hours": list(range(6, 22))},
            "location_restrictions": [],
            "device_restrictions": []
        })
        
        # Admin policy
        self.create_policy({
            "name": "Admin Access",
            "description": "Administrative access to system",
            "resource": "admin_resource",
            "access_type": ["read", "write", "execute", "delete", "admin"],
            "required_trust_level": "privileged",
            "verification_methods": ["password", "mfa", "certificate"],
            "conditions": {},
            "time_restrictions": {},
            "location_restrictions": ["trusted_location"],
            "device_restrictions": ["trusted_device"]
        })
    
    def _initialize_risk_factors(self):
        """Initialize risk factor configurations"""
        self.risk_factors = {
            "ip_weight": 0.3,
            "device_weight": 0.2,
            "location_weight": 0.2,
            "time_weight": 0.15,
            "behavioral_weight": 0.15,
            "risk_thresholds": {
                "low": 0.3,
                "medium": 0.6,
                "high": 0.8,
                "critical": 1.0
            }
        }
    
    def save_state(self, filepath: str):
        """Save zero-trust state"""
        state_data = {
            "policies": {policy_id: self._policy_to_dict(policy) for policy_id, policy in self.policies.items()},
            "trust_contexts": {session_id: self._context_to_dict(context) for session_id, context in self.trust_contexts.items()},
            "verification_results": [self._result_to_dict(result) for result in self.verification_results],
            "risk_factors": self.risk_factors,
            "device_profiles": self.device_profiles,
            "location_profiles": self.location_profiles,
            "saved_at": datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(state_data, f, indent=2, default=str)
    
    def load_state(self, filepath: str):
        """Load zero-trust state"""
        try:
            with open(filepath, 'r') as f:
                state_data = json.load(f)
            
            # Restore policies
            for policy_id, policy_data in state_data.get("policies", {}).items():
                policy = self._dict_to_policy(policy_data)
                self.policies[policy_id] = policy
            
            # Restore other data
            self.risk_factors = state_data.get("risk_factors", {})
            self.device_profiles = state_data.get("device_profiles", {})
            self.location_profiles = state_data.get("location_profiles", {})
            
            return True
        except Exception:
            return False
    
    def _policy_to_dict(self, policy: AccessPolicy) -> Dict[str, Any]:
        """Convert policy to dictionary"""
        return {
            "policy_id": policy.policy_id,
            "name": policy.name,
            "description": policy.description,
            "resource": policy.resource,
            "access_type": [at.value for at in policy.access_type],
            "required_trust_level": policy.required_trust_level.value,
            "verification_methods": [vm.value for vm in policy.verification_methods],
            "conditions": policy.conditions,
            "time_restrictions": policy.time_restrictions,
            "location_restrictions": policy.location_restrictions,
            "device_restrictions": policy.device_restrictions
        }
    
    def _dict_to_policy(self, policy_data: Dict[str, Any]) -> AccessPolicy:
        """Convert dictionary to policy"""
        return AccessPolicy(
            policy_id=policy_data["policy_id"],
            name=policy_data["name"],
            description=policy_data["description"],
            resource=policy_data["resource"],
            access_type=[AccessType(at) for at in policy_data["access_type"]],
            required_trust_level=TrustLevel(policy_data["required_trust_level"]),
            verification_methods=[VerificationMethod(vm) for vm in policy_data["verification_methods"]],
            conditions=policy_data.get("conditions", {}),
            time_restrictions=policy_data.get("time_restrictions", {}),
            location_restrictions=policy_data.get("location_restrictions", []),
            device_restrictions=policy_data.get("device_restrictions", [])
        )
    
    def _context_to_dict(self, context: TrustContext) -> Dict[str, Any]:
        """Convert context to dictionary"""
        return {
            "user_id": context.user_id,
            "session_id": context.session_id,
            "ip_address": context.ip_address,
            "user_agent": context.user_agent,
            "device_id": context.device_id,
            "location": context.location,
            "time_of_access": context.time_of_access.isoformat(),
            "risk_score": context.risk_score,
            "previous_accesses": [access.isoformat() for access in context.previous_accesses],
            "device_trust": context.device_trust,
            "location_trust": context.location_trust
        }
    
    def _result_to_dict(self, result: VerificationResult) -> Dict[str, Any]:
        """Convert result to dictionary"""
        return {
            "verified": result.verified,
            "trust_level": result.trust_level.value,
            "access_granted": result.access_granted,
            "verification_methods_used": [vm.value for vm in result.verification_methods_used],
            "risk_score": result.risk_score,
            "reasons": result.reasons,
            "expires_at": result.expires_at.isoformat(),
            "context": self._context_to_dict(result.context)
        }

# Export main class
__all__ = ['ZeroTrust', 'TrustContext', 'AccessPolicy', 'VerificationResult', 'TrustLevel', 'AccessType', 'VerificationMethod']
