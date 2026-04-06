"""
SECURITY/api/rate_limiter.py
Rate limiting implementation - token bucket, sliding window, fixed window algorithms
Primary source: COOKIE_DOG_API_Documentation.txt, COOKIE_DOG_Technical_Specifications.txt
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum
import time
import json
import threading
from datetime import datetime, timedelta
from collections import defaultdict, deque

class RateLimitAlgorithm(Enum):
    """Rate limiting algorithms"""
    TOKEN_BUCKET = "token_bucket"
    SLIDING_WINDOW = "sliding_window"
    FIXED_WINDOW = "fixed_window"
    LEAKY_BUCKET = "leaky_bucket"
    ADAPTIVE = "adaptive"

class LimitType(Enum):
    """Types of rate limits"""
    REQUESTS_PER_SECOND = "requests_per_second"
    REQUESTS_PER_MINUTE = "requests_per_minute"
    REQUESTS_PER_HOUR = "requests_per_hour"
    REQUESTS_PER_DAY = "requests_per_day"
    CONCURRENT_REQUESTS = "concurrent_requests"

class LimitScope(Enum):
    """Scope of rate limiting"""
    GLOBAL = "global"
    PER_USER = "per_user"
    PER_IP = "per_ip"
    PER_ENDPOINT = "per_endpoint"
    PER_API_KEY = "per_api_key"

@dataclass
class RateLimit:
    """Rate limit configuration"""
    limit_id: str
    algorithm: RateLimitAlgorithm
    limit_type: LimitType
    limit_value: int
    scope: LimitScope
    window_size: Optional[int]
    burst_size: Optional[int]
    refill_rate: Optional[float]
    created_at: datetime
    metadata: Dict[str, Any]

@dataclass
class LimitResult:
    """Rate limiting result"""
    allowed: bool
    remaining: int
    reset_time: Optional[datetime]
    retry_after: Optional[int]
    limit: RateLimit
    metadata: Dict[str, Any]

class RateLimiter:
    """Advanced rate limiting implementation"""
    
    def __init__(self):
        self.limits: Dict[str, RateLimit] = {}
        self.limiters: Dict[str, Any] = {}
        self.counters: Dict[str, Any] = {}
        self.tokens: Dict[str, Any] = {}
        self.windows: Dict[str, Any] = {}
        self.adaptive_configs: Dict[str, Any] = {}
        self.blacklist: List[str] = []
        self.whitelist: List[str] = []
        self.lock = threading.Lock()
        
        # Initialize storage
        self._initialize_storage()
    
    def create_limit(self, limit_config: Dict[str, Any]) -> RateLimit:
        """Create new rate limit"""
        limit_id = limit_config.get("limit_id", f"limit_{int(time.time())}")
        
        limit = RateLimit(
            limit_id=limit_id,
            algorithm=RateLimitAlgorithm(limit_config.get("algorithm", "token_bucket")),
            limit_type=LimitType(limit_config.get("limit_type", "requests_per_minute")),
            limit_value=limit_config.get("limit_value", 100),
            scope=LimitScope(limit_config.get("scope", "global")),
            window_size=limit_config.get("window_size"),
            burst_size=limit_config.get("burst_size"),
            refill_rate=limit_config.get("refill_rate"),
            created_at=datetime.now(),
            metadata=limit_config.get("metadata", {})
        )
        
        self.limits[limit_id] = limit
        
        # Initialize limiter based on algorithm
        if limit.algorithm == RateLimitAlgorithm.TOKEN_BUCKET:
            self._initialize_token_bucket(limit_id, limit)
        elif limit.algorithm == RateLimitAlgorithm.SLIDING_WINDOW:
            self._initialize_sliding_window(limit_id, limit)
        elif limit.algorithm == RateLimitAlgorithm.FIXED_WINDOW:
            self._initialize_fixed_window(limit_id, limit)
        elif limit.algorithm == RateLimitAlgorithm.LEAKY_BUCKET:
            self._initialize_leaky_bucket(limit_id, limit)
        elif limit.algorithm == RateLimitAlgorithm.ADAPTIVE:
            self._initialize_adaptive_limiter(limit_id, limit)
        
        return limit
    
    def check_limit(self, limit_id: str, key: str, 
                  request_time: Optional[datetime] = None) -> LimitResult:
        """Check if request is allowed based on rate limit"""
        if limit_id not in self.limits:
            return LimitResult(
                allowed=False,
                remaining=0,
                reset_time=None,
                retry_after=None,
                limit=None,
                metadata={"error": "Limit not found"}
            )
        
        limit = self.limits[limit_id]
        
        # Check blacklist/whitelist
        if key in self.blacklist:
            return LimitResult(
                allowed=False,
                remaining=0,
                reset_time=None,
                retry_after=3600,  # 1 hour
                limit=limit,
                metadata={"reason": "blacklisted"}
            )
        
        if key in self.whitelist:
            return LimitResult(
                allowed=True,
                remaining=limit.limit_value,
                reset_time=None,
                retry_after=None,
                limit=limit,
                metadata={"reason": "whitelisted"}
            )
        
        # Check based on algorithm
        if limit.algorithm == RateLimitAlgorithm.TOKEN_BUCKET:
            return self._check_token_bucket(limit_id, key, request_time)
        elif limit.algorithm == RateLimitAlgorithm.SLIDING_WINDOW:
            return self._check_sliding_window(limit_id, key, request_time)
        elif limit.algorithm == RateLimitAlgorithm.FIXED_WINDOW:
            return self._check_fixed_window(limit_id, key, request_time)
        elif limit.algorithm == RateLimitAlgorithm.LEAKY_BUCKET:
            return self._check_leaky_bucket(limit_id, key, request_time)
        elif limit.algorithm == RateLimitAlgorithm.ADAPTIVE:
            return self._check_adaptive_limiter(limit_id, key, request_time)
        
        return LimitResult(
            allowed=False,
            remaining=0,
            reset_time=None,
            retry_after=None,
            limit=limit,
            metadata={"error": "Unsupported algorithm"}
        )
    
    def consume_token(self, limit_id: str, key: str, tokens: int = 1) -> LimitResult:
        """Consume tokens from rate limiter"""
        limit = self.limits.get(limit_id)
        if not limit:
            return LimitResult(
                allowed=False,
                remaining=0,
                reset_time=None,
                retry_after=None,
                limit=None,
                metadata={"error": "Limit not found"}
            )
        
        if limit.algorithm == RateLimitAlgorithm.TOKEN_BUCKET:
            return self._consume_token_bucket(limit_id, key, tokens)
        
        return LimitResult(
            allowed=False,
            remaining=0,
            reset_time=None,
            retry_after=None,
            limit=limit,
            metadata={"error": "Token consumption only supported for token bucket"}
        )
    
    def reset_limit(self, limit_id: str, key: Optional[str] = None):
        """Reset rate limit counter"""
        if limit_id not in self.limits:
            return {"error": "Limit not found"}
        
        limit = self.limits[limit_id]
        
        if key is None:
            # Reset entire limiter
            if limit.algorithm == RateLimitAlgorithm.TOKEN_BUCKET:
                self.tokens[limit_id] = {}
            elif limit.algorithm == RateLimitAlgorithm.SLIDING_WINDOW:
                self.windows[limit_id] = {}
            elif limit.algorithm == RateLimitAlgorithm.FIXED_WINDOW:
                self.counters[limit_id] = {}
            elif limit.algorithm == RateLimitAlgorithm.LEAKY_BUCKET:
                self.counters[limit_id] = {}
            elif limit.algorithm == RateLimitAlgorithm.ADAPTIVE:
                self.adaptive_configs[limit_id] = {}
        else:
            # Reset specific key
            if limit.algorithm == RateLimitAlgorithm.TOKEN_BUCKET:
                if limit_id in self.tokens and key in self.tokens[limit_id]:
                    del self.tokens[limit_id][key]
            elif limit.algorithm == RateLimitAlgorithm.SLIDING_WINDOW:
                if limit_id in self.windows and key in self.windows[limit_id]:
                    del self.windows[limit_id][key]
            elif limit.algorithm == RateLimitAlgorithm.FIXED_WINDOW:
                if limit_id in self.counters and key in self.counters[limit_id]:
                    del self.counters[limit_id][key]
        
        return {"limit_id": limit_id, "key": key, "reset_at": datetime.now().isoformat()}
    
    def get_limit_status(self, limit_id: str, key: str) -> Dict[str, Any]:
        """Get current status of rate limit"""
        if limit_id not in self.limits:
            return {"error": "Limit not found"}
        
        limit = self.limits[limit_id]
        status = {
            "limit_id": limit_id,
            "key": key,
            "algorithm": limit.algorithm.value,
            "limit_type": limit.limit_type.value,
            "limit_value": limit.limit_value,
            "scope": limit.scope.value,
            "current_status": {}
        }
        
        if limit.algorithm == RateLimitAlgorithm.TOKEN_BUCKET:
            status["current_status"] = self._get_token_bucket_status(limit_id, key)
        elif limit.algorithm == RateLimitAlgorithm.SLIDING_WINDOW:
            status["current_status"] = self._get_sliding_window_status(limit_id, key)
        elif limit.algorithm == RateLimitAlgorithm.FIXED_WINDOW:
            status["current_status"] = self._get_fixed_window_status(limit_id, key)
        elif limit.algorithm == RateLimitAlgorithm.LEAKY_BUCKET:
            status["current_status"] = self._get_leaky_bucket_status(limit_id, key)
        elif limit.algorithm == RateLimitAlgorithm.ADAPTIVE:
            status["current_status"] = self._get_adaptive_status(limit_id, key)
        
        return status
    
    def add_to_blacklist(self, key: str, reason: str = ""):
        """Add key to blacklist"""
        if key not in self.blacklist:
            self.blacklist.append(key)
        
        return {"key": key, "blacklisted": True, "reason": reason, "added_at": datetime.now().isoformat()}
    
    def add_to_whitelist(self, key: str, reason: str = ""):
        """Add key to whitelist"""
        if key not in self.whitelist:
            self.whitelist.append(key)
        
        return {"key": key, "whitelisted": True, "reason": reason, "added_at": datetime.now().isoformat()}
    
    def remove_from_blacklist(self, key: str):
        """Remove key from blacklist"""
        if key in self.blacklist:
            self.blacklist.remove(key)
        
        return {"key": key, "blacklisted": False, "removed_at": datetime.now().isoformat()}
    
    def remove_from_whitelist(self, key: str):
        """Remove key from whitelist"""
        if key in self.whitelist:
            self.whitelist.remove(key)
        
        return {"key": key, "whitelisted": False, "removed_at": datetime.now().isoformat()}
    
    def _initialize_storage(self):
        """Initialize storage structures"""
        self.tokens = defaultdict(dict)
        self.counters = defaultdict(dict)
        self.windows = defaultdict(dict)
        self.adaptive_configs = defaultdict(dict)
    
    def _initialize_token_bucket(self, limit_id: str, limit: RateLimit):
        """Initialize token bucket limiter"""
        self.tokens[limit_id] = defaultdict(lambda: {
            'tokens': limit.burst_size or limit.limit_value,
            'last_refill': time.time()
        })
    
    def _initialize_sliding_window(self, limit_id: str, limit: RateLimit):
        """Initialize sliding window limiter"""
        self.windows[limit_id] = defaultdict(lambda: deque())
    
    def _initialize_fixed_window(self, limit_id: str, limit: RateLimit):
        """Initialize fixed window limiter"""
        self.counters[limit_id] = defaultdict(int)
    
    def _initialize_leaky_bucket(self, limit_id: str, limit: RateLimit):
        """Initialize leaky bucket limiter"""
        self.counters[limit_id] = defaultdict(lambda: {
            'tokens': limit.limit_value,
            'last_leak': time.time()
        })
    
    def _initialize_adaptive_limiter(self, limit_id: str, limit: RateLimit):
        """Initialize adaptive limiter"""
        self.adaptive_configs[limit_id] = defaultdict(lambda: {
            'base_limit': limit.limit_value,
            'current_limit': limit.limit_value,
            'violation_count': 0,
            'adjustment_factor': 1.0,
            'last_adjustment': time.time()
        })
    
    def _check_token_bucket(self, limit_id: str, key: str, 
                        request_time: Optional[datetime] = None) -> LimitResult:
        """Check token bucket rate limit"""
        limit = self.limits[limit_id]
        bucket = self.tokens[limit_id][key]
        current_time = time.time()
        
        # Refill tokens
        time_passed = current_time - bucket['last_refill']
        if limit.refill_rate:
            tokens_to_add = time_passed * limit.refill_rate
            bucket['tokens'] = min(limit.burst_size or limit.limit_value, 
                                   bucket['tokens'] + tokens_to_add)
        
        bucket['last_refill'] = current_time
        
        # Check if request is allowed
        if bucket['tokens'] >= 1:
            bucket['tokens'] -= 1
            return LimitResult(
                allowed=True,
                remaining=int(bucket['tokens']),
                reset_time=None,
                retry_after=None,
                limit=limit,
                metadata={"bucket_size": bucket['tokens'], "refill_rate": limit.refill_rate}
            )
        else:
            # Calculate retry time
            retry_time = int((1 - bucket['tokens']) / limit.refill_rate) if limit.refill_rate else 60
            
            return LimitResult(
                allowed=False,
                remaining=0,
                reset_time=None,
                retry_after=retry_time,
                limit=limit,
                metadata={"bucket_size": bucket['tokens'], "refill_rate": limit.refill_rate}
            )
    
    def _check_sliding_window(self, limit_id: str, key: str, 
                           request_time: Optional[datetime] = None) -> LimitResult:
        """Check sliding window rate limit"""
        limit = self.limits[limit_id]
        window = self.windows[limit_id][key]
        current_time = time.time()
        window_size = limit.window_size or 60
        
        # Remove old entries
        while window and current_time - window[0] > window_size:
            window.popleft()
        
        # Check if under limit
        if len(window) < limit.limit_value:
            window.append(current_time)
            return LimitResult(
                allowed=True,
                remaining=limit.limit_value - len(window),
                reset_time=None,
                retry_after=None,
                limit=limit,
                metadata={"window_size": len(window), "window_duration": window_size}
            )
        else:
            # Calculate when oldest request will expire
            oldest_request = window[0] if window else current_time
            retry_time = int(window_size - (current_time - oldest_request))
            
            return LimitResult(
                allowed=False,
                remaining=0,
                reset_time=None,
                retry_after=retry_time,
                limit=limit,
                metadata={"window_size": len(window), "window_duration": window_size}
            )
    
    def _check_fixed_window(self, limit_id: str, key: str, 
                         request_time: Optional[datetime] = None) -> LimitResult:
        """Check fixed window rate limit"""
        limit = self.limits[limit_id]
        counter = self.counters[limit_id][key]
        current_time = time.time()
        window_size = limit.window_size or 60
        
        # Check if we need to reset window
        if 'last_reset' not in counter or current_time - counter['last_reset'] > window_size:
            counter['count'] = 0
            counter['last_reset'] = current_time
        
        # Check if under limit
        if counter['count'] < limit.limit_value:
            counter['count'] += 1
            return LimitResult(
                allowed=True,
                remaining=limit.limit_value - counter['count'],
                reset_time=None,
                retry_after=None,
                limit=limit,
                metadata={"count": counter['count'], "reset_time": counter['last_reset']}
            )
        else:
            # Calculate reset time
            reset_time = counter['last_reset'] + window_size
            retry_time = int(reset_time - current_time)
            
            return LimitResult(
                allowed=False,
                remaining=0,
                reset_time=datetime.fromtimestamp(reset_time),
                retry_after=retry_time,
                limit=limit,
                metadata={"count": counter['count'], "reset_time": counter['last_reset']}
            )
    
    def _check_leaky_bucket(self, limit_id: str, key: str, 
                          request_time: Optional[datetime] = None) -> LimitResult:
        """Check leaky bucket rate limit"""
        limit = self.limits[limit_id]
        bucket = self.counters[limit_id][key]
        current_time = time.time()
        
        # Leak tokens
        time_passed = current_time - bucket['last_leak']
        leak_rate = limit.refill_rate or (limit.limit_value / 60)  # Default: leak full bucket per minute
        tokens_to_leak = time_passed * leak_rate
        
        bucket['tokens'] = max(0, bucket['tokens'] - tokens_to_leak)
        bucket['last_leak'] = current_time
        
        # Check if request is allowed
        if bucket['tokens'] > 0:
            bucket['tokens'] -= 1
            return LimitResult(
                allowed=True,
                remaining=int(bucket['tokens']),
                reset_time=None,
                retry_after=None,
                limit=limit,
                metadata={"bucket_size": bucket['tokens'], "leak_rate": leak_rate}
            )
        else:
            # Calculate when bucket will have tokens
            tokens_needed = 1
            time_to_wait = tokens_needed / leak_rate
            
            return LimitResult(
                allowed=False,
                remaining=0,
                reset_time=None,
                retry_after=int(time_to_wait),
                limit=limit,
                metadata={"bucket_size": bucket['tokens'], "leak_rate": leak_rate}
            )
    
    def _check_adaptive_limiter(self, limit_id: str, key: str, 
                            request_time: Optional[datetime] = None) -> LimitResult:
        """Check adaptive rate limit"""
        limit = self.limits[limit_id]
        config = self.adaptive_configs[limit_id][key]
        current_time = time.time()
        
        # Adjust limit based on violation history
        time_since_adjustment = current_time - config['last_adjustment']
        if time_since_adjustment > 3600:  # 1 hour
            # Reset adjustment factor gradually
            if config['violation_count'] > 0:
                config['adjustment_factor'] *= 0.9  # Reduce limit
            else:
                config['adjustment_factor'] = min(1.5, config['adjustment_factor'] * 1.1)  # Increase limit
            
            config['current_limit'] = int(config['base_limit'] * config['adjustment_factor'])
            config['violation_count'] = 0
            config['last_adjustment'] = current_time
        
        # Use current limit as regular rate limit
        current_limit = config['current_limit']
        
        # Check counter
        if 'count' not in config:
            config['count'] = 0
            config['window_start'] = current_time
        
        # Reset window if needed
        window_size = limit.window_size or 60
        if current_time - config['window_start'] > window_size:
            config['count'] = 0
            config['window_start'] = current_time
        
        # Check if under limit
        if config['count'] < current_limit:
            config['count'] += 1
            return LimitResult(
                allowed=True,
                remaining=current_limit - config['count'],
                reset_time=None,
                retry_after=None,
                limit=limit,
                metadata={"count": config['count'], "current_limit": current_limit, "adjustment_factor": config['adjustment_factor']}
            )
        else:
            config['violation_count'] += 1
            reset_time = config['window_start'] + window_size
            retry_time = int(reset_time - current_time)
            
            return LimitResult(
                allowed=False,
                remaining=0,
                reset_time=None,
                retry_after=retry_time,
                limit=limit,
                metadata={"count": config['count'], "current_limit": current_limit, "violation_count": config['violation_count']}
            )
    
    def _consume_token_bucket(self, limit_id: str, key: str, tokens: int) -> LimitResult:
        """Consume multiple tokens from bucket"""
        limit = self.limits[limit_id]
        bucket = self.tokens[limit_id][key]
        
        if bucket['tokens'] >= tokens:
            bucket['tokens'] -= tokens
            return LimitResult(
                allowed=True,
                remaining=int(bucket['tokens']),
                reset_time=None,
                retry_after=None,
                limit=limit,
                metadata={"consumed": tokens, "remaining": bucket['tokens']}
            )
        else:
            return LimitResult(
                allowed=False,
                remaining=0,
                reset_time=None,
                retry_after=None,
                limit=limit,
                metadata={"error": "Not enough tokens", "available": bucket['tokens']}
            )
    
    def _get_token_bucket_status(self, limit_id: str, key: str) -> Dict[str, Any]:
        """Get token bucket status"""
        bucket = self.tokens[limit_id][key]
        return {
            "tokens": bucket['tokens'],
            "last_refill": bucket['last_refill'],
            "capacity": self.limits[limit_id].burst_size or self.limits[limit_id].limit_value
        }
    
    def _get_sliding_window_status(self, limit_id: str, key: str) -> Dict[str, Any]:
        """Get sliding window status"""
        window = self.windows[limit_id][key]
        return {
            "requests": len(window),
            "requests_data": list(window),
            "window_size": self.limits[limit_id].window_size or 60
        }
    
    def _get_fixed_window_status(self, limit_id: str, key: str) -> Dict[str, Any]:
        """Get fixed window status"""
        counter = self.counters[limit_id][key]
        return {
            "count": counter['count'],
            "last_reset": counter.get('last_reset', 0),
            "window_size": self.limits[limit_id].window_size or 60
        }
    
    def _get_leaky_bucket_status(self, limit_id: str, key: str) -> Dict[str, Any]:
        """Get leaky bucket status"""
        bucket = self.counters[limit_id][key]
        return {
            "tokens": bucket['tokens'],
            "last_leak": bucket['last_leak'],
            "leak_rate": self.limits[limit_id].refill_rate or (self.limits[limit_id].limit_value / 60)
        }
    
    def _get_adaptive_status(self, limit_id: str, key: str) -> Dict[str, Any]:
        """Get adaptive limiter status"""
        config = self.adaptive_configs[limit_id][key]
        return {
            "count": config['count'],
            "current_limit": config['current_limit'],
            "base_limit": config['base_limit'],
            "adjustment_factor": config['adjustment_factor'],
            "violation_count": config['violation_count'],
            "last_adjustment": config['last_adjustment'],
            "window_start": config['window_start']
        }
    
    def save_state(self, filepath: str):
        """Save rate limiter state"""
        state_data = {
            "limits": {limit_id: self._limit_to_dict(limit) for limit_id, limit in self.limits.items()},
            "tokens": dict(self.tokens),
            "counters": dict(self.counters),
            "windows": {limit_id: {key: list(window) for key, window in self.windows.items()} for limit_id, window in self.windows.items()},
            "adaptive_configs": dict(self.adaptive_configs),
            "blacklist": self.blacklist,
            "whitelist": self.whitelist,
            "saved_at": datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(state_data, f, indent=2, default=str)
    
    def load_state(self, filepath: str):
        """Load rate limiter state"""
        try:
            with open(filepath, 'r') as f:
                state_data = json.load(f)
            
            # Restore limits
            for limit_id, limit_data in state_data.get("limits", {}).items():
                limit = self._dict_to_limit(limit_data)
                self.limits[limit_id] = limit
            
            # Restore other data
            self.tokens = defaultdict(dict, state_data.get("tokens", {}))
            self.counters = defaultdict(dict, state_data.get("counters", {}))
            
            # Restore windows (convert back to deque)
            windows_data = state_data.get("windows", {})
            for limit_id, key_data in windows_data.items():
                self.windows[limit_id] = defaultdict(deque, {
                    key: deque(key_data) for key, key_data in key_data.items()
                })
            
            self.adaptive_configs = defaultdict(dict, state_data.get("adaptive_configs", {}))
            self.blacklist = state_data.get("blacklist", [])
            self.whitelist = state_data.get("whitelist", [])
            
            return True
        except Exception:
            return False
    
    def _limit_to_dict(self, limit: RateLimit) -> Dict[str, Any]:
        """Convert limit to dictionary"""
        return {
            "limit_id": limit.limit_id,
            "algorithm": limit.algorithm.value,
            "limit_type": limit.limit_type.value,
            "limit_value": limit.limit_value,
            "scope": limit.scope.value,
            "window_size": limit.window_size,
            "burst_size": limit.burst_size,
            "refill_rate": limit.refill_rate,
            "created_at": limit.created_at.isoformat(),
            "metadata": limit.metadata
        }
    
    def _dict_to_limit(self, limit_data: Dict[str, Any]) -> RateLimit:
        """Convert dictionary to limit"""
        return RateLimit(
            limit_id=limit_data["limit_id"],
            algorithm=RateLimitAlgorithm(limit_data["algorithm"]),
            limit_type=LimitType(limit_data["limit_type"]),
            limit_value=limit_data["limit_value"],
            scope=LimitScope(limit_data["scope"]),
            window_size=limit_data.get("window_size"),
            burst_size=limit_data.get("burst_size"),
            refill_rate=limit_data.get("refill_rate"),
            created_at=datetime.fromisoformat(limit_data["created_at"]),
            metadata=limit_data.get("metadata", {})
        )

# Export main class
__all__ = ['RateLimiter', 'RateLimit', 'LimitResult', 'RateLimitAlgorithm', 'LimitType', 'LimitScope']
