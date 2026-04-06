"""
SECURITY/api/api_lifecycle.py
API lifecycle management - design, versioning, gateway, rate limiting, governance
Primary source: COOKIE_DOG_API_Documentation.txt, COOKIE_DOG_Technical_Specifications.txt
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum
import time
import json
import re
from datetime import datetime, timedelta

class ApiVersionStatus(Enum):
    """API version status"""
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    SUNSET = "sunset"
    BETA = "beta"
    ALPHA = "alpha"
    RETIRED = "retired"

class ChangeType(Enum):
    """Types of API changes"""
    BREAKING = "breaking"
    ADDITIVE = "additive"
    DEPRECATION = "deprecation"
    REMOVAL = "removal"
    SECURITY = "security"
    DOCUMENTATION = "documentation"

class GovernanceLevel(Enum):
    """Governance levels"""
    STRICT = "strict"
    MODERATE = "moderate"
    FLEXIBLE = "flexible"

@dataclass
class ApiEndpoint:
    """API endpoint definition"""
    path: str
    method: str
    description: str
    parameters: Dict[str, Any]
    responses: Dict[str, Any]
    deprecated: bool
    deprecation_date: Optional[datetime]
    sunset_date: Optional[datetime]
    version: str
    security: Dict[str, Any]
    rate_limit: Dict[str, Any]

@dataclass
class ApiVersion:
    """API version definition"""
    version: str
    status: ApiVersionStatus
    release_date: datetime
    deprecation_date: Optional[datetime]
    sunset_date: Optional[datetime]
    endpoints: List[ApiEndpoint]
    changelog: List[Dict[str, Any]]
    migration_guide: Optional[str]
    compatibility_matrix: Dict[str, Any]

@dataclass
class ApiContract:
    """API contract specification"""
    name: str
    base_url: str
    version: str
    authentication: Dict[str, Any]
    rate_limiting: Dict[str, Any]
    endpoints: List[ApiEndpoint]
    schemas: Dict[str, Any]
    metadata: Dict[str, Any]
    governance: Dict[str, Any]

class ApiLifecycle:
    """API lifecycle management with security integration"""
    
    def __init__(self):
        self.contracts: Dict[str, ApiContract] = {}
        self.versions: Dict[str, ApiVersion] = {}
        self.deprecation_policies: Dict[str, Any] = {}
        self.gateways: Dict[str, Any] = {}
        self.rate_limiters: Dict[str, Any] = {}
        self.governance_rules: Dict[str, Any] = {}
        self.change_log: List[Dict[str, Any]] = []
        
        # Initialize default configurations
        self._initialize_deprecation_policies()
        self._initialize_governance_rules()
    
    def design(self, spec: Dict[str, Any]) -> ApiContract:
        """Design API from specification"""
        contract = ApiContract(
            name=spec.get("name", "Unnamed API"),
            base_url=spec.get("base_url", ""),
            version=spec.get("version", "1.0.0"),
            authentication=spec.get("authentication", {}),
            rate_limiting=spec.get("rate_limiting", {}),
            endpoints=[],
            schemas=spec.get("schemas", {}),
            metadata=spec.get("metadata", {}),
            governance=spec.get("governance", {})
        )
        
        # Parse endpoints from spec
        for endpoint_spec in spec.get("endpoints", []):
            endpoint = ApiEndpoint(
                path=endpoint_spec["path"],
                method=endpoint_spec["method"],
                description=endpoint_spec.get("description", ""),
                parameters=endpoint_spec.get("parameters", {}),
                responses=endpoint_spec.get("responses", {}),
                deprecated=endpoint_spec.get("deprecated", False),
                deprecation_date=None,
                sunset_date=None,
                version=contract.version,
                security=endpoint_spec.get("security", {}),
                rate_limit=endpoint_spec.get("rate_limit", {})
            )
            contract.endpoints.append(endpoint)
        
        self.contracts[f"{contract.name}_{contract.version}"] = contract
        return contract
    
    def version(self, api_name: str, semver: str, change_type: ChangeType, 
               change_description: str) -> ApiVersion:
        """Create new API version with change tracking"""
        # Validate semantic version
        if not self._validate_semver(semver):
            raise ValueError(f"Invalid semantic version: {semver}")
        
        # Get previous version if exists
        previous_version = self._get_previous_version(api_name)
        
        version = ApiVersion(
            version=semver,
            status=ApiVersionStatus.ACTIVE,
            release_date=datetime.now(),
            deprecation_date=None,
            sunset_date=None,
            endpoints=[],
            changelog=[],
            migration_guide=None,
            compatibility_matrix={}
        )
        
        # Add changelog entry
        changelog_entry = {
            "version": semver,
            "change_type": change_type.value,
            "description": change_description,
            "timestamp": datetime.now().isoformat(),
            "previous_version": previous_version.version if previous_version else None,
            "breaking_changes": self._identify_breaking_changes(change_type, change_description),
            "migration_required": change_type in [ChangeType.BREAKING, ChangeType.DEPRECATION]
        }
        
        version.changelog.append(changelog_entry)
        
        # Update compatibility matrix
        if previous_version:
            version.compatibility_matrix = self._build_compatibility_matrix(previous_version, version, change_type)
        
        # Store version
        self.versions[f"{api_name}_{semver}"] = version
        
        # Log change
        self._log_change(api_name, semver, change_type, change_description)
        
        return version
    
    def deprecate(self, api_name: str, version: str, 
                  deprecation_date: Optional[datetime] = None) -> Dict[str, Any]:
        """Deprecate API version"""
        version_key = f"{api_name}_{version}"
        if version_key not in self.versions:
            return {"error": "Version not found"}
        
        version_info = self.versions[version_key]
        version_info.status = ApiVersionStatus.DEPRECATED
        version_info.deprecation_date = deprecation_date or datetime.now()
        
        # Calculate sunset date based on policy
        sunset_days = self.deprecation_policies.get("min_sunset_period", 180)
        version_info.sunset_date = version_info.deprecation_date + timedelta(days=sunset_days)
        
        # Log deprecation
        self._log_change(api_name, version, ChangeType.DEPRECATION, 
                      f"Version {version} deprecated")
        
        return {
            "api_name": api_name,
            "version": version,
            "status": version_info.status.value,
            "deprecation_date": version_info.deprecation_date.isoformat(),
            "sunset_date": version_info.sunset_date.isoformat(),
            "sunset_days": sunset_days
        }
    
    def detect_breaking_change(self, old_contract: ApiContract, 
                           new_contract: ApiContract) -> List[Dict[str, Any]]:
        """Detect breaking changes between contracts"""
        breaking_changes = []
        
        # Compare endpoints
        old_endpoints = {f"{ep.path}:{ep.method}": ep for ep in old_contract.endpoints}
        new_endpoints = {f"{ep.path}:{ep.method}": ep for ep in new_contract.endpoints}
        
        # Check for removed endpoints
        for key, old_ep in old_endpoints.items():
            if key not in new_endpoints:
                breaking_changes.append({
                    "type": ChangeType.REMOVAL,
                    "description": f"Endpoint {old_ep.method} {old_ep.path} removed",
                    "endpoint": old_ep,
                    "severity": "high"
                })
        
        # Check for modified endpoints
        for key, new_ep in new_endpoints.items():
            if key in old_endpoints:
                old_ep = old_endpoints[key]
                changes = self._compare_endpoints(old_ep, new_ep)
                breaking_changes.extend(changes)
        
        # Check for security changes
        security_changes = self._compare_security(old_contract, new_contract)
        breaking_changes.extend(security_changes)
        
        return breaking_changes
    
    def configure_gateway(self, api_name: str, version: str, 
                      gateway_config: Dict[str, Any]) -> Dict[str, Any]:
        """Configure API gateway"""
        version_key = f"{api_name}_{version}"
        if version_key not in self.versions:
            return {"error": "Version not found"}
        
        version_info = self.versions[version_key]
        
        gateway = {
            "api_name": api_name,
            "version": version,
            "status": version_info.status.value,
            "endpoints": [f"{ep.method} {ep.path}" for ep in version_info.endpoints],
            "gateway_config": gateway_config,
            "routes": self._build_gateway_routes(version_info.endpoints),
            "middleware": gateway_config.get("middleware", [
                "authentication",
                "rate_limiting",
                "cors",
                "logging",
                "error_handling",
                "security"
            ]),
            "load_balancer": gateway_config.get("load_balancer", {
                "algorithm": "round_robin",
                "health_check": True,
                "session_affinity": False
            }),
            "security": gateway_config.get("security", {
                "authentication_required": True,
                "rate_limiting_enabled": True,
                "cors_enabled": True,
                "https_only": True
            })
        }
        
        self.gateways[version_key] = gateway
        
        return {
            "gateway_id": f"gateway_{api_name}_{version}",
            "api_name": api_name,
            "version": version,
            "routes_count": len(gateway["routes"]),
            "middleware_count": len(gateway["middleware"]),
            "configured_at": datetime.now().isoformat()
        }
    
    def set_rate_limiting(self, api_name: str, version: str, 
                        rate_limit_config: Dict[str, Any]) -> Dict[str, Any]:
        """Set rate limiting configuration"""
        version_key = f"{api_name}_{version}"
        if version_key not in self.versions:
            return {"error": "Version not found"}
        
        version_info = self.versions[version_key]
        
        rate_limiter = {
            "api_name": api_name,
            "version": version,
            "limits": rate_limit_config,
            "algorithms": {
                "token_bucket": self._create_token_bucket_limiter(rate_limit_config),
                "sliding_window": self._create_sliding_window_limiter(rate_limit_config),
                "fixed_window": self._create_fixed_window_limiter(rate_limit_config)
            },
            "global_limits": rate_limit_config.get("global", {
                "requests_per_minute": 1000,
                "requests_per_hour": 60000,
                "requests_per_day": 1000000
            }),
            "endpoint_limits": rate_limit_config.get("endpoints", {}),
            "user_limits": rate_limit_config.get("users", {}),
            "ip_limits": rate_limit_config.get("ips", {}),
            "burst_handling": rate_limit_config.get("burst_handling", {
                "burst_size": 10,
                "refill_rate": 1.0
            })
        }
        
        self.rate_limiters[version_key] = rate_limiter
        
        # Apply rate limiting to endpoints
        for endpoint in version_info.endpoints:
            endpoint.rate_limit = rate_limit_config.get("endpoints", {}).get(
                f"{endpoint.method}:{endpoint.path}", 
                rate_limit_config.get("default", {"requests_per_minute": 100})
            )
        
        return {
            "rate_limiter_id": f"rate_limiter_{api_name}_{version}",
            "api_name": api_name,
            "version": version,
            "limits_applied": len(rate_limit_config.get("endpoints", {})),
            "configured_at": datetime.now().isoformat()
        }
    
    def get_governance_report(self, api_name: str) -> Dict[str, Any]:
        """Get governance report for API"""
        api_versions = {k: v for k, v in self.versions.items() if k.startswith(f"{api_name}_")}
        
        if not api_versions:
            return {"error": "API not found"}
        
        governance_report = {
            "api_name": api_name,
            "governance_level": self.governance_rules.get("level", GovernanceLevel.MODERATE.value),
            "compliance_status": self._check_compliance(api_versions),
            "version_status": {v.version: v.status.value for v in api_versions.values()},
            "deprecation_status": self._get_deprecation_status(api_versions),
            "security_audit": self._audit_security(api_versions),
            "change_history": self._get_change_history(api_name),
            "recommendations": self._get_governance_recommendations(api_versions)
        }
        
        return governance_report
    
    def validate_openapi_spec(self, spec: Dict[str, Any]) -> List[str]:
        """Validate OpenAPI specification"""
        errors = []
        
        # Check required fields
        required_fields = ["openapi", "info", "paths"]
        for field in required_fields:
            if field not in spec:
                errors.append(f"Missing required field: {field}")
        
        # Check info section
        if "info" in spec:
            info = spec["info"]
            if "title" not in info:
                errors.append("Missing API title in info section")
            if "version" not in info:
                errors.append("Missing API version in info section")
            if "description" not in info:
                errors.append("Missing API description in info section")
        
        # Check paths
        if "paths" in spec:
            paths = spec["paths"]
            for path, path_item in paths.items():
                if not path.startswith("/"):
                    errors.append(f"Path must start with '/': {path}")
                
                for method, operation in path_item.items():
                    if method.upper() not in ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]:
                        errors.append(f"Invalid HTTP method: {method}")
                    
                    # Check operation ID
                    if "operationId" not in operation:
                        errors.append(f"Missing operationId for {method} {path}")
                    
                    # Check responses
                    if "responses" not in operation:
                        errors.append(f"Missing responses for {method} {path}")
        
        # Check security
        if "components" in spec and "securitySchemes" in spec["components"]:
            security_schemes = spec["components"]["securitySchemes"]
            if not security_schemes:
                errors.append("No security schemes defined")
        
        return errors
    
    def setup_graphql_schema(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Setup GraphQL schema"""
        return {
            "schema": schema,
            "resolvers": {},
            "context": {},
            "middleware": [
                "authentication",
                "rate_limiting",
                "logging",
                "security"
            ],
            "subscriptions": {},
            "playground": {
                "enabled": True,
                "endpoint": "/graphql"
            },
            "introspection": {
                "enabled": True
            },
            "security": {
                "authentication_required": True,
                "rate_limiting_enabled": True,
                "query_complexity_limits": {
                    "max_depth": 10,
                    "max_complexity": 1000
                }
            }
        }
    
    def _validate_semver(self, version: str) -> bool:
        """Validate semantic version"""
        semver_pattern = r'^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$'
        return bool(re.match(semver_pattern, version))
    
    def _get_previous_version(self, api_name: str) -> Optional[ApiVersion]:
        """Get previous version of API"""
        api_versions = [v for k, v in self.versions.items() if k.startswith(f"{api_name}_")]
        
        if not api_versions:
            return None
        
        # Sort by version and get latest
        api_versions.sort(key=lambda x: x.version, reverse=True)
        return api_versions[0] if api_versions else None
    
    def _identify_breaking_changes(self, change_type: ChangeType, description: str) -> List[str]:
        """Identify breaking changes"""
        breaking_changes = []
        
        if change_type == ChangeType.BREAKING:
            breaking_changes.append(description)
        elif change_type == ChangeType.DEPRECATION:
            breaking_changes.append(f"Deprecated: {description}")
        elif change_type == ChangeType.REMOVAL:
            breaking_changes.append(f"Removed: {description}")
        
        return breaking_changes
    
    def _build_compatibility_matrix(self, old_version: ApiVersion, 
                                new_version: ApiVersion, change_type: ChangeType) -> Dict[str, Any]:
        """Build compatibility matrix"""
        compatibility = {
            "backward_compatible": change_type not in [ChangeType.BREAKING, ChangeType.REMOVAL],
            "forward_compatible": change_type not in [ChangeType.BREAKING],
            "migration_required": change_type in [ChangeType.BREAKING, ChangeType.DEPRECATION],
            "breaking_changes": self._identify_breaking_changes(change_type, ""),
            "migration_path": self._generate_migration_path(old_version, new_version, change_type)
        }
        
        return compatibility
    
    def _compare_endpoints(self, old_ep: ApiEndpoint, new_ep: ApiEndpoint) -> List[Dict[str, Any]]:
        """Compare two endpoints for breaking changes"""
        changes = []
        
        # Check method changes
        if old_ep.method != new_ep.method:
            changes.append({
                "type": ChangeType.BREAKING,
                "description": f"Method changed from {old_ep.method} to {new_ep.method}",
                "severity": "high"
            })
        
        # Check parameter changes
        old_params = set(old_ep.parameters.keys())
        new_params = set(new_ep.parameters.keys())
        
        # Removed parameters
        for param in old_params - new_params:
            changes.append({
                "type": ChangeType.BREAKING,
                "description": f"Parameter '{param}' removed",
                "severity": "high"
            })
        
        # Changed parameter types
        for param in old_params & new_params:
            old_type = old_ep.parameters[param].get("type")
            new_type = new_ep.parameters[param].get("type")
            if old_type != new_type:
                changes.append({
                    "type": ChangeType.BREAKING,
                    "description": f"Parameter '{param}' type changed from {old_type} to {new_type}",
                    "severity": "high"
                })
        
        # Check response changes
        old_responses = set(old_ep.responses.keys())
        new_responses = set(new_ep.responses.keys())
        
        # Removed response codes
        for code in old_responses - new_responses:
            if code.startswith("2"):
                changes.append({
                    "type": ChangeType.BREAKING,
                    "description": f"Success response code {code} removed",
                    "severity": "medium"
                })
        
        return changes
    
    def _compare_security(self, old_contract: ApiContract, new_contract: ApiContract) -> List[Dict[str, Any]]:
        """Compare security configurations"""
        changes = []
        
        # Check authentication changes
        old_auth = old_contract.authentication.get("required", False)
        new_auth = new_contract.authentication.get("required", False)
        
        if old_auth != new_auth:
            changes.append({
                "type": ChangeType.SECURITY,
                "description": f"Authentication requirement changed from {old_auth} to {new_auth}",
                "severity": "high"
            })
        
        # Check endpoint security changes
        for old_ep in old_contract.endpoints:
            new_ep = next((ep for ep in new_contract.endpoints 
                           if ep.path == old_ep.path and ep.method == old_ep.method), None)
            
            if new_ep:
                old_security = old_ep.security.get("authentication_required", False)
                new_security = new_ep.security.get("authentication_required", False)
                
                if old_security != new_security:
                    changes.append({
                        "type": ChangeType.SECURITY,
                        "description": f"Security requirement changed for {old_ep.method} {old_ep.path}",
                        "severity": "high"
                    })
        
        return changes
    
    def _build_gateway_routes(self, endpoints: List[ApiEndpoint]) -> List[Dict[str, Any]]:
        """Build gateway routes from endpoints"""
        routes = []
        
        for endpoint in endpoints:
            route = {
                "path": endpoint.path,
                "method": endpoint.method,
                "handler": f"{endpoint.method}_{endpoint.path.replace('/', '_').replace('{', '').replace('}', '')}",
                "middleware": [
                    "authentication",
                    "rate_limiting",
                    "cors",
                    "validation",
                    "security"
                ],
                "security": endpoint.security,
                "rate_limit": endpoint.rate_limit
            }
            routes.append(route)
        
        return routes
    
    def _create_token_bucket_limiter(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Create token bucket rate limiter"""
        return {
            "type": "token_bucket",
            "capacity": config.get("capacity", 100),
            "refill_rate": config.get("refill_rate", 10),
            "tokens_per_request": config.get("tokens_per_request", 1),
            "burst_size": config.get("burst_size", 20)
        }
    
    def _create_sliding_window_limiter(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Create sliding window rate limiter"""
        return {
            "type": "sliding_window",
            "window_size": config.get("window_size", 60),  # seconds
            "max_requests": config.get("max_requests", 100),
            "cleanup_interval": config.get("cleanup_interval", 10)
        }
    
    def _create_fixed_window_limiter(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Create fixed window rate limiter"""
        return {
            "type": "fixed_window",
            "window_size": config.get("window_size", 60),  # seconds
            "max_requests": config.get("max_requests", 100),
            "reset_time": config.get("reset_time", 0)
        }
    
    def _log_change(self, api_name: str, version: str, change_type: ChangeType, description: str):
        """Log API change"""
        change_entry = {
            "api_name": api_name,
            "version": version,
            "change_type": change_type.value,
            "description": description,
            "timestamp": datetime.now().isoformat(),
            "id": len(self.change_log) + 1
        }
        
        self.change_log.append(change_entry)
    
    def _check_compliance(self, versions: Dict[str, ApiVersion]) -> Dict[str, Any]:
        """Check compliance for API versions"""
        compliance = {
            "deprecation_policy": "compliant",
            "security_standards": "compliant",
            "documentation": "compliant",
            "versioning": "compliant",
            "issues": []
        }
        
        # Check deprecation policy compliance
        for version_info in versions.values():
            if version_info.status == ApiVersionStatus.DEPRECATED:
                if not version_info.sunset_date:
                    compliance["deprecation_policy"] = "non_compliant"
                    compliance["issues"].append("Deprecated version without sunset date")
        
        return compliance
    
    def _get_deprecation_status(self, versions: Dict[str, ApiVersion]) -> Dict[str, Any]:
        """Get deprecation status"""
        status = {
            "total_versions": len(versions),
            "active_versions": len([v for v in versions.values() if v.status == ApiVersionStatus.ACTIVE]),
            "deprecated_versions": len([v for v in versions.values() if v.status == ApiVersionStatus.DEPRECATED]),
            "sunset_versions": len([v for v in versions.values() if v.status == ApiVersionStatus.SUNSET]),
            "upcoming_sunset": []
        }
        
        # Check for upcoming sunsets
        for version_info in versions.values():
            if (version_info.sunset_date and 
                version_info.sunset_date < datetime.now() + timedelta(days=30) and
                version_info.sunset_date > datetime.now()):
                status["upcoming_sunset"].append({
                    "version": version_info.version,
                    "sunset_date": version_info.sunset_date.isoformat(),
                    "days_until_sunset": (version_info.sunset_date - datetime.now()).days
                })
        
        return status
    
    def _audit_security(self, versions: Dict[str, ApiVersion]) -> Dict[str, Any]:
        """Audit security of API versions"""
        audit = {
            "authentication_required": True,
            "encryption_enabled": True,
            "rate_limiting_enabled": True,
            "cors_configured": True,
            "security_headers": True,
            "vulnerabilities": [],
            "recommendations": []
        }
        
        # Check for common security issues
        for version_info in versions.values():
            for endpoint in version_info.endpoints:
                if not endpoint.security.get("authentication_required", True):
                    audit["vulnerabilities"].append(f"Unauthenticated endpoint: {endpoint.method} {endpoint.path}")
                
                if not endpoint.security.get("rate_limit", None):
                    audit["vulnerabilities"].append(f"No rate limiting: {endpoint.method} {endpoint.path}")
        
        if audit["vulnerabilities"]:
            audit["security_score"] = "low"
        else:
            audit["security_score"] = "high"
        
        return audit
    
    def _get_change_history(self, api_name: str) -> List[Dict[str, Any]]:
        """Get change history for API"""
        return [change for change in self.change_log if change["api_name"] == api_name]
    
    def _get_governance_recommendations(self, versions: Dict[str, ApiVersion]) -> List[str]:
        """Get governance recommendations"""
        recommendations = []
        
        # Check for version management
        active_versions = [v for v in versions.values() if v.status == ApiVersionStatus.ACTIVE]
        if len(active_versions) > 3:
            recommendations.append("Consider retiring old active versions")
        
        # Check for deprecation management
        deprecated_versions = [v for v in versions.values() if v.status == ApiVersionStatus.DEPRECATED]
        for version_info in deprecated_versions:
            if not version_info.sunset_date:
                recommendations.append(f"Set sunset date for deprecated version {version_info.version}")
        
        # Check for security
        audit = self._audit_security(versions)
        if audit["vulnerabilities"]:
            recommendations.append("Address security vulnerabilities in deprecated versions")
        
        return recommendations
    
    def _generate_migration_path(self, old_version: ApiVersion, 
                               new_version: ApiVersion, change_type: ChangeType) -> str:
        """Generate migration path"""
        if change_type == ChangeType.BREAKING:
            return f"Breaking changes detected. Migration guide required from {old_version.version} to {new_version.version}"
        elif change_type == ChangeType.DEPRECATION:
            return f"Version {old_version.version} deprecated. Migrate to {new_version.version} before sunset"
        else:
            return f"Compatible upgrade from {old_version.version} to {new_version.version}"
    
    def _initialize_deprecation_policies(self):
        """Initialize deprecation policies"""
        self.deprecation_policies = {
            "min_deprecation_period": 90,  # days
            "min_sunset_period": 180,      # days
            "notification_channels": ["email", "api_documentation", "blog"],
            "warning_frequency": 30,          # days
            "auto_sunset": True,
            "grace_period": 30              # days after sunset
        }
    
    def _initialize_governance_rules(self):
        """Initialize governance rules"""
        self.governance_rules = {
            "level": GovernanceLevel.MODERATE.value,
            "versioning_policy": "semantic",
            "deprecation_policy": "strict",
            "security_policy": "high",
            "documentation_policy": "required",
            "testing_policy": "required",
            "review_process": "required",
            "compliance_standards": ["OWASP", "OAuth2", "OpenAPI"]
        }
    
    def save_state(self, filepath: str):
        """Save API lifecycle state"""
        state_data = {
            "contracts": {name: self._contract_to_dict(contract) for name, contract in self.contracts.items()},
            "versions": {name: self._version_to_dict(version) for name, version in self.versions.items()},
            "deprecation_policies": self.deprecation_policies,
            "gateways": self.gateways,
            "rate_limiters": self.rate_limiters,
            "governance_rules": self.governance_rules,
            "change_log": self.change_log,
            "saved_at": datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(state_data, f, indent=2, default=str)
    
    def load_state(self, filepath: str):
        """Load API lifecycle state"""
        try:
            with open(filepath, 'r') as f:
                state_data = json.load(f)
            
            # Restore data
            for name, contract_data in state_data.get("contracts", {}).items():
                contract = self._dict_to_contract(contract_data)
                self.contracts[name] = contract
            
            for name, version_data in state_data.get("versions", {}).items():
                version = self._dict_to_version(version_data)
                self.versions[name] = version
            
            self.deprecation_policies = state_data.get("deprecation_policies", {})
            self.gateways = state_data.get("gateways", {})
            self.rate_limiters = state_data.get("rate_limiters", {})
            self.governance_rules = state_data.get("governance_rules", {})
            self.change_log = state_data.get("change_log", [])
            
            return True
        except Exception:
            return False
    
    def _contract_to_dict(self, contract: ApiContract) -> Dict[str, Any]:
        """Convert contract to dictionary"""
        return {
            "name": contract.name,
            "base_url": contract.base_url,
            "version": contract.version,
            "authentication": contract.authentication,
            "rate_limiting": contract.rate_limiting,
            "endpoints": [self._endpoint_to_dict(ep) for ep in contract.endpoints],
            "schemas": contract.schemas,
            "metadata": contract.metadata,
            "governance": contract.governance
        }
    
    def _dict_to_contract(self, contract_data: Dict[str, Any]) -> ApiContract:
        """Convert dictionary to contract"""
        return ApiContract(
            name=contract_data["name"],
            base_url=contract_data["base_url"],
            version=contract_data["version"],
            authentication=contract_data.get("authentication", {}),
            rate_limiting=contract_data.get("rate_limiting", {}),
            endpoints=[self._dict_to_endpoint(ep) for ep in contract_data.get("endpoints", [])],
            schemas=contract_data.get("schemas", {}),
            metadata=contract_data.get("metadata", {}),
            governance=contract_data.get("governance", {})
        )
    
    def _endpoint_to_dict(self, endpoint: ApiEndpoint) -> Dict[str, Any]:
        """Convert endpoint to dictionary"""
        return {
            "path": endpoint.path,
            "method": endpoint.method,
            "description": endpoint.description,
            "parameters": endpoint.parameters,
            "responses": endpoint.responses,
            "deprecated": endpoint.deprecated,
            "deprecation_date": endpoint.deprecation_date.isoformat() if endpoint.deprecation_date else None,
            "sunset_date": endpoint.sunset_date.isoformat() if endpoint.sunset_date else None,
            "version": endpoint.version,
            "security": endpoint.security,
            "rate_limit": endpoint.rate_limit
        }
    
    def _dict_to_endpoint(self, endpoint_data: Dict[str, Any]) -> ApiEndpoint:
        """Convert dictionary to endpoint"""
        return ApiEndpoint(
            path=endpoint_data["path"],
            method=endpoint_data["method"],
            description=endpoint_data.get("description", ""),
            parameters=endpoint_data.get("parameters", {}),
            responses=endpoint_data.get("responses", {}),
            deprecated=endpoint_data.get("deprecated", False),
            deprecation_date=datetime.fromisoformat(endpoint_data["deprecation_date"]) if endpoint_data.get("deprecation_date") else None,
            sunset_date=datetime.fromisoformat(endpoint_data["sunset_date"]) if endpoint_data.get("sunset_date") else None,
            version=endpoint_data.get("version", "1.0.0"),
            security=endpoint_data.get("security", {}),
            rate_limit=endpoint_data.get("rate_limit", {})
        )
    
    def _version_to_dict(self, version: ApiVersion) -> Dict[str, Any]:
        """Convert version to dictionary"""
        return {
            "version": version.version,
            "status": version.status.value,
            "release_date": version.release_date.isoformat(),
            "deprecation_date": version.deprecation_date.isoformat() if version.deprecation_date else None,
            "sunset_date": version.sunset_date.isoformat() if version.sunset_date else None,
            "endpoints": [self._endpoint_to_dict(ep) for ep in version.endpoints],
            "changelog": version.changelog,
            "migration_guide": version.migration_guide,
            "compatibility_matrix": version.compatibility_matrix
        }
    
    def _dict_to_version(self, version_data: Dict[str, Any]) -> ApiVersion:
        """Convert dictionary to version"""
        return ApiVersion(
            version=version_data["version"],
            status=ApiVersionStatus(version_data["status"]),
            release_date=datetime.fromisoformat(version_data["release_date"]),
            deprecation_date=datetime.fromisoformat(version_data["deprecation_date"]) if version_data.get("deprecation_date") else None,
            sunset_date=datetime.fromisoformat(version_data["sunset_date"]) if version_data.get("sunset_date") else None,
            endpoints=[self._dict_to_endpoint(ep) for ep in version_data.get("endpoints", [])],
            changelog=version_data.get("changelog", []),
            migration_guide=version_data.get("migration_guide"),
            compatibility_matrix=version_data.get("compatibility_matrix", {})
        )

# Export main class
__all__ = ['ApiLifecycle', 'ApiContract', 'ApiVersion', 'ApiEndpoint', 'ApiVersionStatus', 'ChangeType', 'GovernanceLevel']
