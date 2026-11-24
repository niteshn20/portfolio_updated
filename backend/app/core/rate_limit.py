import time
import threading
from abc import ABC, abstractmethod
from typing import Tuple, Dict


class BaseRateLimiter(ABC):
    @abstractmethod
    def check_and_record(self, key: str) -> Tuple[bool, int]:
        """Atomically checks if key is allowed and records attempt."""
        pass

    @abstractmethod
    def reset(self, key: str) -> None:
        """Resets failed attempts upon successful login."""
        pass


class InMemorySlidingWindowRateLimiter(BaseRateLimiter):
    """
    Thread-safe in-memory sliding-window rate limiter.
    
    Architectural boundary note:
    This implementation is process-local and resets upon service restart.
    It is suitable for single-instance deployments (such as Render starter instances)
    running Uvicorn with a single worker (--workers 1).
    Future multi-instance deployments can implement BaseRateLimiter with Redis.
    """

    def __init__(self, max_attempts: int = 5, window_seconds: int = 15 * 60):
        self._max_attempts = max_attempts
        self._window_seconds = window_seconds
        # key -> (attempt_count, window_expiry_timestamp)
        self._attempts: Dict[str, Tuple[int, float]] = {}
        self._lock = threading.Lock()

    def check_and_record(self, key: str) -> Tuple[bool, int]:
        now = time.time()
        with self._lock:
            record = self._attempts.get(key)
            if not record or now > record[1]:
                # First attempt in new window
                self._attempts[key] = (1, now + self._window_seconds)
                return True, 0

            count, expiry = record
            if count >= self._max_attempts:
                # Already blocked
                retry_after = max(1, int(expiry - now) + 1)
                return False, retry_after

            # Increment count
            new_count = count + 1
            self._attempts[key] = (new_count, expiry)
            return True, 0

    def reset(self, key: str) -> None:
        with self._lock:
            self._attempts.pop(key, None)


# Default singleton instance
rate_limiter = InMemorySlidingWindowRateLimiter()

# Dedicated rate limiter for public contact submissions (5 submissions per 10 minutes)
contact_rate_limiter = InMemorySlidingWindowRateLimiter(max_attempts=5, window_seconds=10 * 60)
