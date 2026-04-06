"""
SECURITY/api/gateway.py
API gateway pattern - routing, middleware, load balancing, security
Primary source: COOKIE_DOG_API_Documentation.txt, COOKIE_DOG_Technical_Specifications.txt
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum
import time
import json
import threading
import asyncio
from datetime import datetime, timedelta
from collections import defaultdict
import hashlib
import secrets

class GatewayStatus(Enum):
    """Gateway status"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    ERROR = "error"
    STARTING = "starting"
    STOPPING = "stopping"

class LoadBalancerAlgorithm(Enum):
    """Load balancing algorithms"""
    ROUND_ROBIN = "round_robin"
    LEAST_CONNECTIONS = "least_connections"
    WEIGHTED_ROUND_ROBIN = "weighted_round_robin"
    IP_HASH = "ip_hash"
    RANDOM = "random"
    RESPONSE_TIME = "response_time"

class MiddlewareType(Enum):
    """Middleware types"""
    AUTHENTICATION = "authentication"
    AUTHORIZATION = "authorization"
    RATE_LIMITING = "rate_limiting"
    CORS = "cors"
    LOGGING = "logging"
    METRICS = "metrics"
    COMPRESSION = "compression"
    SECURITY = "security"
    VALIDATION = "validation"
    TRANSFORMATION = "transformation"

@dataclass
class Route:
    """Gateway route definition"""
    path: str
    method: str
    handler: str
    middleware: List[MiddlewareType]
    upstream: List[str]
    load_balancer: LoadBalancerAlgorithm
    timeout: int
    retry_count: int
    circuit_breaker: Dict[str, Any]
    metadata: Dict[str, Any]

@dataclass
class Upstream:
    """Upstream service definition"""
    id: str
    host: str
    port: int
    protocol: str
    weight: int
    max_connections: int
    current_connections: int
    health_check: Dict[str, Any]
    status: GatewayStatus
    last_health_check: datetime
    response_time: float
    error_count: int

@dataclass
class MiddlewareConfig:
    """Middleware configuration"""
    type: MiddlewareType
    enabled: bool
    config: Dict[str, Any]
    order: int
    conditions: Dict[str, Any]

@dataclass
class GatewayRequest:
    """Gateway request context"""
    request_id: str
    method: str
    path: str
    headers: Dict[str, str]
    query_params: Dict[str, str]
    body: Any
    client_ip: str
    user_agent: str
    timestamp: datetime
    metadata: Dict[str, Any]

@dataclass
class GatewayResponse:
    """Gateway response context"""
    request_id: str
    status_code: int
    headers: Dict[str, str]
    body: Any
    response_time: float
    upstream_id: str
    middleware_executed: List[str]
    errors: List[str]
    metadata: Dict[str, Any]

class ApiGateway:
    """Advanced API gateway with security and load balancing"""
    
    def __init__(self):
        self.routes: Dict[str, Route] = {}
        self.upstreams: Dict[str, Upstream] = {}
        self.middleware: Dict[str, MiddlewareConfig] = {}
        self.circuit_breakers: Dict[str, Any] = {}
        self.rate_limiters: Dict[str, Any] = {}
        self.health_checkers: Dict[str, Any] = {}
        self.metrics: Dict[str, Any] = {}
        self.status = GatewayStatus.INACTIVE
        self.request_count = 0
        self.error_count = 0
        self.lock = threading.Lock()
        
        # Initialize default middleware
        self._initialize_middleware()
        self._initialize_metrics()
    
    def start(self) -> Dict[str, Any]:
        """Start the gateway"""
        with self.lock:
            if self.status == GatewayStatus.ACTIVE:
                return {"status": "already_active"}
            
            self.status = GatewayStatus.STARTING
            
            # Start health checkers
            self._start_health_checkers()
            
            # Initialize circuit breakers
            self._initialize_circuit_breakers()
            
            # Start metrics collection
            self._start_metrics_collection()
            
            self.status = GatewayStatus.ACTIVE
            
            return {
                "status": "started",
                "routes_count": len(self.routes),
                "upstreams_count": len(self.upstreams),
                "middleware_count": len(self.middleware),
                "started_at": datetime.now().isoformat()
            }
    
    def stop(self) -> Dict[str, Any]:
        """Stop the gateway"""
        with self.lock:
            if self.status == GatewayStatus.INACTIVE:
                return {"status": "already_stopped"}
            
            self.status = GatewayStatus.STOPPING
            
            # Stop health checkers
            self._stop_health_checkers()
            
            # Stop metrics collection
            self._stop_metrics_collection()
            
            self.status = GatewayStatus.INACTIVE
            
            return {
                "status": "stopped",
                "total_requests": self.request_count,
                "total_errors": self.error_count,
                "stopped_at": datetime.now().isoformat()
            }
    
    def add_route(self, route_config: Dict[str, Any]) -> Route:
        """Add new route to gateway"""
        route_id = f"{route_config['method']}:{route_config['path']}"
        
        route = Route(
            path=route_config["path"],
            method=route_config["method"],
            handler=route_config.get("handler", f"handler_{route_id}"),
            middleware=[MiddlewareType(mw) for mw in route_config.get("middleware", [])],
            upstream=route_config.get("upstream", []),
            load_balancer=LoadBalancerAlgorithm(route_config.get("load_balancer", "round_robin")),
            timeout=route_config.get("timeout", 30),
            retry_count=route_config.get("retry_count", 3),
            circuit_breaker=route_config.get("circuit_breaker", {}),
            metadata=route_config.get("metadata", {})
        )
        
        self.routes[route_id] = route
        
        return route
    
    def add_upstream(self, upstream_config: Dict[str, Any]) -> Upstream:
        """Add upstream service"""
        upstream_id = upstream_config.get("id", f"upstream_{int(time.time())}")
        
        upstream = Upstream(
            id=upstream_id,
            host=upstream_config["host"],
            port=upstream_config.get("port", 80),
            protocol=upstream_config.get("protocol", "http"),
            weight=upstream_config.get("weight", 1),
            max_connections=upstream_config.get("max_connections", 100),
            current_connections=0,
            health_check=upstream_config.get("health_check", {}),
            status=GatewayStatus.INACTIVE,
            last_health_check=datetime.now(),
            response_time=0.0,
            error_count=0
        )
        
        self.upstreams[upstream_id] = upstream
        
        # Start health checking
        self._start_health_checker(upstream_id)
        
        return upstream
    
    def configure_middleware(self, middleware_config: Dict[str, Any]) -> MiddlewareConfig:
        """Configure middleware"""
        middleware_id = middleware_config.get("id", f"middleware_{int(time.time())}")
        
        middleware = MiddlewareConfig(
            type=MiddlewareType(middleware_config["type"]),
            enabled=middleware_config.get("enabled", True),
            config=middleware_config.get("config", {}),
            order=middleware_config.get("order", 0),
            conditions=middleware_config.get("conditions", {})
        )
        
        self.middleware[middleware_id] = middleware
        
        return middleware
    
    def handle_request(self, request: GatewayRequest) -> GatewayResponse:
        """Handle incoming request through gateway"""
        if self.status != GatewayStatus.ACTIVE:
            return GatewayResponse(
                request_id=request.request_id,
                status_code=503,
                headers={"Content-Type": "application/json"},
                body={"error": "Gateway not available"},
                response_time=0.0,
                upstream_id="",
                middleware_executed=[],
                errors=["Gateway not available"],
                metadata={}
            )
        
        start_time = time.time()
        self.request_count += 1
        
        try:
            # Find matching route
            route_id = f"{request.method}:{request.path}"
            route = self._find_matching_route(request.method, request.path)
            
            if not route:
                return GatewayResponse(
                    request_id=request.request_id,
                    status_code=404,
                    headers={"Content-Type": "application/json"},
                    body={"error": "Route not found"},
                    response_time=time.time() - start_time,
                    upstream_id="",
                    middleware_executed=[],
                    errors=["Route not found"],
                    metadata={}
                )
            
            # Execute middleware chain
            middleware_result = self._execute_middleware_chain(request, route)
            if not middleware_result["allowed"]:
                return GatewayResponse(
                    request_id=request.request_id,
                    status_code=middleware_result["status_code"],
                    headers=middleware_result.get("headers", {}),
                    body=middleware_result.get("body", {}),
                    response_time=time.time() - start_time,
                    upstream_id="",
                    middleware_executed=middleware_result["executed"],
                    errors=middleware_result.get("errors", []),
                    metadata={}
                )
            
            # Select upstream
            upstream = self._select_upstream(route.upstream, request)
            
            if not upstream:
                return GatewayResponse(
                    request_id=request.request_id,
                    status_code=503,
                    headers={"Content-Type": "application/json"},
                    body={"error": "No available upstream"},
                    response_time=time.time() - start_time,
                    upstream_id="",
                    middleware_executed=middleware_result["executed"],
                    errors=["No available upstream"],
                    metadata={}
                )
            
            # Check circuit breaker
            if self._is_circuit_breaker_open(upstream.id):
                return GatewayResponse(
                    request_id=request.request_id,
                    status_code=503,
                    headers={"Content-Type": "application/json"},
                    body={"error": "Circuit breaker open"},
                    response_time=time.time() - start_time,
                    upstream_id=upstream.id,
                    middleware_executed=middleware_result["executed"],
                    errors=["Circuit breaker open"],
                    metadata={}
                )
            
            # Forward request to upstream
            response = self._forward_request(upstream, request, route)
            
            # Update metrics
            self._update_metrics(request, response, upstream)
            
            return response
        
        except Exception as e:
            self.error_count += 1
            return GatewayResponse(
                request_id=request.request_id,
                status_code=500,
                headers={"Content-Type": "application/json"},
                body={"error": f"Internal server error: {str(e)}"},
                response_time=time.time() - start_time,
                upstream_id="",
                middleware_executed=[],
                errors=[str(e)],
                metadata={}
            )
    
    def get_status(self) -> Dict[str, Any]:
        """Get gateway status"""
        return {
            "status": self.status.value,
            "uptime": self._calculate_uptime(),
            "total_requests": self.request_count,
            "total_errors": self.error_count,
            "error_rate": self.error_count / max(1, self.request_count),
            "routes_count": len(self.routes),
            "upstreams_count": len(self.upstreams),
            "active_upstreams": len([u for u in self.upstreams.values() if u.status == GatewayStatus.ACTIVE]),
            "middleware_count": len(self.middleware),
            "enabled_middleware": len([m for m in self.middleware.values() if m.enabled]),
            "metrics": self._get_current_metrics(),
            "last_updated": datetime.now().isoformat()
        }
    
    def get_metrics(self, time_range: Optional[tuple] = None) -> Dict[str, Any]:
        """Get gateway metrics"""
        return {
            "time_range": time_range,
            "request_count": self.request_count,
            "error_count": self.error_count,
            "error_rate": self.error_count / max(1, self.request_count),
            "average_response_time": self._calculate_average_response_time(),
            "upstream_metrics": self._get_upstream_metrics(),
            "route_metrics": self._get_route_metrics(),
            "middleware_metrics": self._get_middleware_metrics(),
            "circuit_breaker_status": self._get_circuit_breaker_status()
        }
    
    def _find_matching_route(self, method: str, path: str) -> Optional[Route]:
        """Find matching route for request"""
        # Exact match first
        route_id = f"{method}:{path}"
        if route_id in self.routes:
            return self.routes[route_id]
        
        # Pattern matching
        for route in self.routes.values():
            if route.method == method and self._path_matches(path, route.path):
                return route
        
        return None
    
    def _path_matches(self, request_path: str, route_path: str) -> bool:
        """Check if request path matches route path"""
        # Simple pattern matching (would use regex in production)
        if route_path == request_path:
            return True
        
        # Handle wildcard paths
        if route_path.endswith("*"):
            prefix = route_path[:-1]
            return request_path.startswith(prefix)
        
        # Handle parameterized paths
        route_parts = route_path.split("/")
        request_parts = request_path.split("/")
        
        if len(route_parts) != len(request_parts):
            return False
        
        for i, (route_part, request_part) in enumerate(zip(route_parts, request_parts)):
            if route_part.startswith(":"):
                continue  # Parameter
            elif route_part != request_part:
                return False
        
        return True
    
    def _execute_middleware_chain(self, request: GatewayRequest, route: Route) -> Dict[str, Any]:
        """Execute middleware chain"""
        result = {
            "allowed": True,
            "status_code": 200,
            "headers": {},
            "body": None,
            "executed": [],
            "errors": []
        }
        
        # Sort middleware by order
        sorted_middleware = sorted(
            [m for m in self.middleware.values() if m.enabled and m.type in route.middleware],
            key=lambda x: x.order
        )
        
        # Execute each middleware
        for middleware in sorted_middleware:
            try:
                middleware_result = self._execute_middleware(middleware, request, result)
                result["executed"].append(middleware.type.value)
                
                if not middleware_result["allowed"]:
                    result["allowed"] = False
                    result["status_code"] = middleware_result.get("status_code", 403)
                    result["errors"].extend(middleware_result.get("errors", []))
                    break
                
                # Update request with middleware modifications
                if "request" in middleware_result:
                    request = middleware_result["request"]
                
                # Update result with middleware modifications
                if "headers" in middleware_result:
                    result["headers"].update(middleware_result["headers"])
                
                if "body" in middleware_result:
                    result["body"] = middleware_result["body"]
            
            except Exception as e:
                result["allowed"] = False
                result["errors"].append(f"Middleware {middleware.type.value} error: {str(e)}")
                break
        
        return result
    
    def _execute_middleware(self, middleware: MiddlewareConfig, 
                          request: GatewayRequest, current_result: Dict[str, Any]) -> Dict[str, Any]:
        """Execute individual middleware"""
        if middleware.type == MiddlewareType.AUTHENTICATION:
            return self._execute_authentication_middleware(middleware, request)
        elif middleware.type == MiddlewareType.AUTHORIZATION:
            return self._execute_authorization_middleware(middleware, request)
        elif middleware.type == MiddlewareType.RATE_LIMITING:
            return self._execute_rate_limiting_middleware(middleware, request)
        elif middleware.type == MiddlewareType.CORS:
            return self._execute_cors_middleware(middleware, request)
        elif middleware.type == MiddlewareType.LOGGING:
            return self._execute_logging_middleware(middleware, request)
        elif middleware.type == MiddlewareType.METRICS:
            return self._execute_metrics_middleware(middleware, request)
        elif middleware.type == MiddlewareType.SECURITY:
            return self._execute_security_middleware(middleware, request)
        elif middleware.type == MiddlewareType.VALIDATION:
            return self._execute_validation_middleware(middleware, request)
        elif middleware.type == MiddlewareType.COMPRESSION:
            return self._execute_compression_middleware(middleware, request)
        else:
            return {"allowed": True}
    
    def _execute_authentication_middleware(self, middleware: MiddlewareConfig, 
                                        request: GatewayRequest) -> Dict[str, Any]:
        """Execute authentication middleware"""
        config = middleware.config
        
        # Check for authentication header
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return {
                "allowed": False,
                "status_code": 401,
                "errors": ["Missing authentication header"]
            }
        
        # Validate token (simplified)
        token = auth_header.replace("Bearer ", "")
        if not self._validate_token(token, config):
            return {
                "allowed": False,
                "status_code": 401,
                "errors": ["Invalid token"]
            }
        
        return {"allowed": True}
    
    def _execute_authorization_middleware(self, middleware: MiddlewareConfig, 
                                       request: GatewayRequest) -> Dict[str, Any]:
        """Execute authorization middleware"""
        config = middleware.config
        
        # Check user permissions (simplified)
        user_permissions = self._get_user_permissions(request)
        required_permissions = config.get("required_permissions", [])
        
        if not all(perm in user_permissions for perm in required_permissions):
            return {
                "allowed": False,
                "status_code": 403,
                "errors": ["Insufficient permissions"]
            }
        
        return {"allowed": True}
    
    def _execute_rate_limiting_middleware(self, middleware: MiddlewareConfig, 
                                        request: GatewayRequest) -> Dict[str, Any]:
        """Execute rate limiting middleware"""
        config = middleware.config
        
        # Check rate limit (simplified)
        client_key = f"{request.client_ip}:{request.method}:{request.path}"
        if not self._check_rate_limit(client_key, config):
            return {
                "allowed": False,
                "status_code": 429,
                "errors": ["Rate limit exceeded"],
                "headers": {"Retry-After": "60"}
            }
        
        return {"allowed": True}
    
    def _execute_cors_middleware(self, middleware: MiddlewareConfig, 
                               request: GatewayRequest) -> Dict[str, Any]:
        """Execute CORS middleware"""
        config = middleware.config
        
        cors_headers = {
            "Access-Control-Allow-Origin": config.get("allowed_origin", "*"),
            "Access-Control-Allow-Methods": config.get("allowed_methods", "GET, POST, PUT, DELETE"),
            "Access-Control-Allow-Headers": config.get("allowed_headers", "Content-Type, Authorization"),
            "Access-Control-Max-Age": config.get("max_age", "86400")
        }
        
        return {
            "allowed": True,
            "headers": cors_headers
        }
    
    def _execute_logging_middleware(self, middleware: MiddlewareConfig, 
                                 request: GatewayRequest) -> Dict[str, Any]:
        """Execute logging middleware"""
        config = middleware.config
        
        log_entry = {
            "timestamp": request.timestamp.isoformat(),
            "request_id": request.request_id,
            "method": request.method,
            "path": request.path,
            "client_ip": request.client_ip,
            "user_agent": request.user_agent,
            "headers": dict(request.headers)
        }
        
        # Log request (simplified)
        print(f"Gateway Request: {json.dumps(log_entry)}")
        
        return {"allowed": True}
    
    def _execute_metrics_middleware(self, middleware: MiddlewareConfig, 
                                  request: GatewayRequest) -> Dict[str, Any]:
        """Execute metrics middleware"""
        config = middleware.config
        
        # Record metrics (simplified)
        metric_key = f"requests:{request.method}:{request.path}"
        if metric_key not in self.metrics:
            self.metrics[metric_key] = {"count": 0, "last_request": None}
        
        self.metrics[metric_key]["count"] += 1
        self.metrics[metric_key]["last_request"] = request.timestamp.isoformat()
        
        return {"allowed": True}
    
    def _execute_security_middleware(self, middleware: MiddlewareConfig, 
                                  request: GatewayRequest) -> Dict[str, Any]:
        """Execute security middleware"""
        config = middleware.config
        
        # Security checks
        security_issues = []
        
        # Check for suspicious headers
        suspicious_headers = ["X-Forwarded-For", "X-Real-IP"]
        for header in suspicious_headers:
            if header in request.headers:
                security_issues.append(f"Suspicious header: {header}")
        
        # Check for SQL injection (simplified)
        if "sql" in request.path.lower():
            security_issues.append("Potential SQL injection")
        
        if security_issues:
            return {
                "allowed": False,
                "status_code": 403,
                "errors": security_issues
            }
        
        return {"allowed": True}
    
    def _execute_validation_middleware(self, middleware: MiddlewareConfig, 
                                    request: GatewayRequest) -> Dict[str, Any]:
        """Execute validation middleware"""
        config = middleware.config
        
        # Validate request (simplified)
        validation_errors = []
        
        # Check required headers
        required_headers = config.get("required_headers", [])
        for header in required_headers:
            if header not in request.headers:
                validation_errors.append(f"Missing required header: {header}")
        
        # Validate content type
        allowed_content_types = config.get("allowed_content_types", [])
        if allowed_content_types:
            content_type = request.headers.get("Content-Type")
            if content_type not in allowed_content_types:
                validation_errors.append(f"Invalid content type: {content_type}")
        
        if validation_errors:
            return {
                "allowed": False,
                "status_code": 400,
                "errors": validation_errors
            }
        
        return {"allowed": True}
    
    def _execute_compression_middleware(self, middleware: MiddlewareConfig, 
                                     request: GatewayRequest) -> Dict[str, Any]:
        """Execute compression middleware"""
        config = middleware.config
        
        # Check if client accepts compression
        accept_encoding = request.headers.get("Accept-Encoding", "")
        if "gzip" in accept_encoding and config.get("enabled", True):
            return {
                "allowed": True,
                "headers": {"Content-Encoding": "gzip"}
            }
        
        return {"allowed": True}
    
    def _select_upstream(self, upstream_ids: List[str], request: GatewayRequest) -> Optional[Upstream]:
        """Select upstream using load balancing algorithm"""
        if not upstream_ids:
            return None
        
        # Filter active upstreams
        active_upstreams = [
            self.upstreams[uid] for uid in upstream_ids
            if uid in self.upstreams and self.upstreams[uid].status == GatewayStatus.ACTIVE
        ]
        
        if not active_upstreams:
            return None
        
        # Select based on algorithm (simplified - using first available)
        # In production, would implement different algorithms
        return active_upstreams[0]
    
    def _forward_request(self, upstream: Upstream, request: GatewayRequest, 
                        route: Route) -> GatewayResponse:
        """Forward request to upstream"""
        start_time = time.time()
        
        try:
            # Simulate HTTP request to upstream
            # In production, would use actual HTTP client
            
            # Update upstream connection count
            upstream.current_connections += 1
            
            # Simulate response
            response_time = time.time() - start_time
            
            response = GatewayResponse(
                request_id=request.request_id,
                status_code=200,
                headers={"Content-Type": "application/json"},
                body={"message": "Response from upstream", "upstream": upstream.id},
                response_time=response_time,
                upstream_id=upstream.id,
                middleware_executed=[],
                errors=[],
                metadata={}
            )
            
            # Update upstream metrics
            upstream.response_time = (upstream.response_time + response_time) / 2
            upstream.current_connections -= 1
            
            return response
        
        except Exception as e:
            upstream.current_connections -= 1
            upstream.error_count += 1
            
            return GatewayResponse(
                request_id=request.request_id,
                status_code=502,
                headers={"Content-Type": "application/json"},
                body={"error": f"Upstream error: {str(e)}"},
                response_time=time.time() - start_time,
                upstream_id=upstream.id,
                middleware_executed=[],
                errors=[str(e)],
                metadata={}
            )
    
    def _validate_token(self, token: str, config: Dict[str, Any]) -> bool:
        """Validate authentication token"""
        # Simplified token validation
        # In production, would integrate with authentication service
        return len(token) > 10 and not token.startswith("invalid")
    
    def _get_user_permissions(self, request: GatewayRequest) -> List[str]:
        """Get user permissions from request"""
        # Simplified permission extraction
        # In production, would integrate with authorization service
        return ["read", "write"]
    
    def _check_rate_limit(self, client_key: str, config: Dict[str, Any]) -> bool:
        """Check rate limit for client"""
        # Simplified rate limiting
        # In production, would integrate with rate limiting service
        return True
    
    def _is_circuit_breaker_open(self, upstream_id: str) -> bool:
        """Check if circuit breaker is open"""
        if upstream_id not in self.circuit_breakers:
            return False
        
        breaker = self.circuit_breakers[upstream_id]
        return breaker.get("state") == "open"
    
    def _update_metrics(self, request: GatewayRequest, response: GatewayResponse, 
                       upstream: Upstream):
        """Update gateway metrics"""
        # Update various metrics
        metrics_key = f"upstream:{upstream.id}"
        if metrics_key not in self.metrics:
            self.metrics[metrics_key] = {
                "requests": 0,
                "errors": 0,
                "response_time_sum": 0,
                "last_request": None
            }
        
        self.metrics[metrics_key]["requests"] += 1
        self.metrics[metrics_key]["response_time_sum"] += response.response_time
        self.metrics[metrics_key]["last_request"] = datetime.now().isoformat()
        
        if response.status_code >= 400:
            self.metrics[metrics_key]["errors"] += 1
    
    def _calculate_uptime(self) -> str:
        """Calculate gateway uptime"""
        # Simplified uptime calculation
        return "99.9%"
    
    def _calculate_average_response_time(self) -> float:
        """Calculate average response time"""
        if not self.metrics:
            return 0.0
        
        total_time = sum(
            m.get("response_time_sum", 0) for m in self.metrics.values()
            if "response_time_sum" in m
        )
        total_requests = sum(
            m.get("requests", 0) for m in self.metrics.values()
            if "requests" in m
        )
        
        return total_time / max(1, total_requests)
    
    def _get_upstream_metrics(self) -> Dict[str, Any]:
        """Get upstream metrics"""
        return {
            upstream_id: {
                "status": upstream.status.value,
                "current_connections": upstream.current_connections,
                "max_connections": upstream.max_connections,
                "response_time": upstream.response_time,
                "error_count": upstream.error_count,
                "last_health_check": upstream.last_health_check.isoformat()
            }
            for upstream_id, upstream in self.upstreams.items()
        }
    
    def _get_route_metrics(self) -> Dict[str, Any]:
        """Get route metrics"""
        return {
            route_id: {
                "method": route.method,
                "path": route.path,
                "upstream_count": len(route.upstream),
                "load_balancer": route.load_balancer.value,
                "timeout": route.timeout
            }
            for route_id, route in self.routes.items()
        }
    
    def _get_middleware_metrics(self) -> Dict[str, Any]:
        """Get middleware metrics"""
        return {
            middleware_id: {
                "type": middleware.type.value,
                "enabled": middleware.enabled,
                "order": middleware.order
            }
            for middleware_id, middleware in self.middleware.items()
        }
    
    def _get_circuit_breaker_status(self) -> Dict[str, Any]:
        """Get circuit breaker status"""
        return self.circuit_breakers
    
    def _get_current_metrics(self) -> Dict[str, Any]:
        """Get current metrics snapshot"""
        return {
            "request_count": self.request_count,
            "error_count": self.error_count,
            "error_rate": self.error_count / max(1, self.request_count),
            "average_response_time": self._calculate_average_response_time(),
            "active_upstreams": len([u for u in self.upstreams.values() if u.status == GatewayStatus.ACTIVE]),
            "total_upstreams": len(self.upstreams)
        }
    
    def _initialize_middleware(self):
        """Initialize default middleware"""
        default_middleware = [
            {
                "id": "logging",
                "type": "logging",
                "enabled": True,
                "config": {"level": "info"},
                "order": 1
            },
            {
                "id": "metrics",
                "type": "metrics",
                "enabled": True,
                "config": {"detailed": False},
                "order": 2
            },
            {
                "id": "cors",
                "type": "cors",
                "enabled": True,
                "config": {
                    "allowed_origin": "*",
                    "allowed_methods": "GET, POST, PUT, DELETE",
                    "allowed_headers": "Content-Type, Authorization"
                },
                "order": 3
            },
            {
                "id": "security",
                "type": "security",
                "enabled": True,
                "config": {"strict_mode": False},
                "order": 4
            }
        ]
        
        for mw_config in default_middleware:
            self.configure_middleware(mw_config)
    
    def _initialize_metrics(self):
        """Initialize metrics collection"""
        self.metrics = {
            "gateway": {
                "started_at": datetime.now().isoformat(),
                "total_requests": 0,
                "total_errors": 0
            }
        }
    
    def _start_health_checkers(self):
        """Start health checking for upstreams"""
        for upstream_id, upstream in self.upstreams.items():
            self._start_health_checker(upstream_id)
    
    def _start_health_checker(self, upstream_id: str):
        """Start health checker for specific upstream"""
        if upstream_id not in self.upstreams:
            return
        
        upstream = self.upstreams[upstream_id]
        
        def health_check():
            while self.status == GatewayStatus.ACTIVE:
                try:
                    # Simulate health check
                    # In production, would make actual health check requests
                    
                    # Update health status
                    upstream.last_health_check = datetime.now()
                    upstream.status = GatewayStatus.ACTIVE
                    
                except Exception:
                    upstream.status = GatewayStatus.ERROR
                    upstream.error_count += 1
                
                # Sleep for health check interval
                time.sleep(30)  # 30 seconds
        
        # Start health checker thread
        health_thread = threading.Thread(target=health_check, daemon=True)
        health_thread.start()
        
        self.health_checkers[upstream_id] = health_thread
    
    def _stop_health_checkers(self):
        """Stop all health checkers"""
        # Health checkers will stop automatically when gateway status changes
        pass
    
    def _initialize_circuit_breakers(self):
        """Initialize circuit breakers"""
        for upstream_id in self.upstreams:
            self.circuit_breakers[upstream_id] = {
                "state": "closed",
                "failure_count": 0,
                "failure_threshold": 5,
                "recovery_timeout": 60,
                "last_failure": None
            }
    
    def _start_metrics_collection(self):
        """Start metrics collection"""
        # Metrics are collected inline in request handling
        pass
    
    def _stop_metrics_collection(self):
        """Stop metrics collection"""
        # Metrics collection stops when gateway stops
        pass
    
    def save_state(self, filepath: str):
        """Save gateway state"""
        state_data = {
            "status": self.status.value,
            "routes": {route_id: self._route_to_dict(route) for route_id, route in self.routes.items()},
            "upstreams": {upstream_id: self._upstream_to_dict(upstream) for upstream_id, upstream in self.upstreams.items()},
            "middleware": {mw_id: self._middleware_to_dict(mw) for mw_id, mw in self.middleware.items()},
            "circuit_breakers": self.circuit_breakers,
            "metrics": self.metrics,
            "request_count": self.request_count,
            "error_count": self.error_count,
            "saved_at": datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(state_data, f, indent=2, default=str)
    
    def load_state(self, filepath: str):
        """Load gateway state"""
        try:
            with open(filepath, 'r') as f:
                state_data = json.load(f)
            
            # Restore data
            self.status = GatewayStatus(state_data.get("status", "inactive"))
            
            for route_id, route_data in state_data.get("routes", {}).items():
                route = self._dict_to_route(route_data)
                self.routes[route_id] = route
            
            for upstream_id, upstream_data in state_data.get("upstreams", {}).items():
                upstream = self._dict_to_upstream(upstream_data)
                self.upstreams[upstream_id] = upstream
            
            for mw_id, mw_data in state_data.get("middleware", {}).items():
                middleware = self._dict_to_middleware(mw_data)
                self.middleware[mw_id] = middleware
            
            self.circuit_breakers = state_data.get("circuit_breakers", {})
            self.metrics = state_data.get("metrics", {})
            self.request_count = state_data.get("request_count", 0)
            self.error_count = state_data.get("error_count", 0)
            
            return True
        except Exception:
            return False
    
    def _route_to_dict(self, route: Route) -> Dict[str, Any]:
        """Convert route to dictionary"""
        return {
            "path": route.path,
            "method": route.method,
            "handler": route.handler,
            "middleware": [mw.value for mw in route.middleware],
            "upstream": route.upstream,
            "load_balancer": route.load_balancer.value,
            "timeout": route.timeout,
            "retry_count": route.retry_count,
            "circuit_breaker": route.circuit_breaker,
            "metadata": route.metadata
        }
    
    def _dict_to_route(self, route_data: Dict[str, Any]) -> Route:
        """Convert dictionary to route"""
        return Route(
            path=route_data["path"],
            method=route_data["method"],
            handler=route_data["handler"],
            middleware=[MiddlewareType(mw) for mw in route_data.get("middleware", [])],
            upstream=route_data.get("upstream", []),
            load_balancer=LoadBalancerAlgorithm(route_data.get("load_balancer", "round_robin")),
            timeout=route_data.get("timeout", 30),
            retry_count=route_data.get("retry_count", 3),
            circuit_breaker=route_data.get("circuit_breaker", {}),
            metadata=route_data.get("metadata", {})
        )
    
    def _upstream_to_dict(self, upstream: Upstream) -> Dict[str, Any]:
        """Convert upstream to dictionary"""
        return {
            "id": upstream.id,
            "host": upstream.host,
            "port": upstream.port,
            "protocol": upstream.protocol,
            "weight": upstream.weight,
            "max_connections": upstream.max_connections,
            "current_connections": upstream.current_connections,
            "health_check": upstream.health_check,
            "status": upstream.status.value,
            "last_health_check": upstream.last_health_check.isoformat(),
            "response_time": upstream.response_time,
            "error_count": upstream.error_count
        }
    
    def _dict_to_upstream(self, upstream_data: Dict[str, Any]) -> Upstream:
        """Convert dictionary to upstream"""
        return Upstream(
            id=upstream_data["id"],
            host=upstream_data["host"],
            port=upstream_data["port"],
            protocol=upstream_data.get("protocol", "http"),
            weight=upstream_data.get("weight", 1),
            max_connections=upstream_data.get("max_connections", 100),
            current_connections=upstream_data.get("current_connections", 0),
            health_check=upstream_data.get("health_check", {}),
            status=GatewayStatus(upstream_data.get("status", "inactive")),
            last_health_check=datetime.fromisoformat(upstream_data["last_health_check"]),
            response_time=upstream_data.get("response_time", 0.0),
            error_count=upstream_data.get("error_count", 0)
        )
    
    def _middleware_to_dict(self, middleware: MiddlewareConfig) -> Dict[str, Any]:
        """Convert middleware to dictionary"""
        return {
            "type": middleware.type.value,
            "enabled": middleware.enabled,
            "config": middleware.config,
            "order": middleware.order,
            "conditions": middleware.conditions
        }
    
    def _dict_to_middleware(self, middleware_data: Dict[str, Any]) -> MiddlewareConfig:
        """Convert dictionary to middleware"""
        return MiddlewareConfig(
            type=MiddlewareType(middleware_data["type"]),
            enabled=middleware_data.get("enabled", True),
            config=middleware_data.get("config", {}),
            order=middleware_data.get("order", 0),
            conditions=middleware_data.get("conditions", {})
        )

# Export main class
__all__ = ['ApiGateway', 'Route', 'Upstream', 'MiddlewareConfig', 'GatewayRequest', 'GatewayResponse', 'GatewayStatus', 'LoadBalancerAlgorithm', 'MiddlewareType']
