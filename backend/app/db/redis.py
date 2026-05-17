import time
from typing import Any, Dict, Optional
import redis
from app.core.config import settings
from app.core.logging import logger

class RedisService:
    def __init__(self):
        self.client: Optional[redis.Redis] = None
        
    def connect(self):
        """
        Builds connection pool to the Redis server configuration.
        """
        if self.client is None:
            try:
                self.client = redis.Redis.from_url(
                    settings.REDIS_URL, 
                    decode_responses=True,
                    socket_timeout=5
                )
                self.client.ping()
                logger.info(f"Connected to Redis successfully at {settings.REDIS_URL}.")
            except Exception as e:
                logger.error("Failed to connect to Redis server.", exc_info=True)
                self.client = None

    def get(self, key: str) -> Optional[str]:
        if not self.client:
            self.connect()
            if not self.client:
                return None
        try:
            return self.client.get(key)
        except Exception:
            logger.error(f"Redis get failed for key: {key}", exc_info=True)
            return None

    def set(self, key: str, value: str, ttl: int = 3600) -> bool:
        if not self.client:
            self.connect()
            if not self.client:
                return False
        try:
            self.client.setex(key, ttl, value)
            return True
        except Exception:
            logger.error(f"Redis set failed for key: {key}", exc_info=True)
            return False

    def check_rate_limit(self, key: str, max_requests: int = 60, window_seconds: int = 60) -> bool:
        """
        Sliding window rate-limiter using Redis sorted sets (zset).
        Returns True if request is allowed, False if rate limited.
        """
        if not self.client:
            self.connect()
            if not self.client:
                # If Redis is down, fail-open to not block system operations
                return True
                
        try:
            now = time.time()
            clear_before = now - window_seconds
            
            # Start pipe for transactional consistency
            pipe = self.client.pipeline()
            # Remove timestamps older than current sliding window
            pipe.zremrangebyscore(key, 0, clear_before)
            # Retrieve remaining timestamps
            pipe.zcard(key)
            # Add current request timestamp
            pipe.zadd(key, {str(now): now})
            # Set TTL on key to auto-clean inactive buckets
            pipe.expire(key, window_seconds + 10)
            
            # Execute pipeline
            _, count, _, _ = pipe.execute()
            
            if count >= max_requests:
                logger.warning(f"Rate limit tripped for key: {key} (Count: {count})")
                return False
            return True
            
        except Exception as e:
            logger.error(f"Error checking rate limits in Redis for key: {key}", exc_info=True)
            return True


# Global Redis Service Singleton
redis_service = RedisService()
