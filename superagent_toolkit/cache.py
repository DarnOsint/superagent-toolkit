"""TTL-based result cache for tool executions."""

from __future__ import annotations

import hashlib
import json
import time
from typing import Any

from .base import BaseTool


class CacheEntry:
    """A single cached result with expiration."""

    __slots__ = ("value", "expires_at")

    def __init__(self, value: Any, ttl: float) -> None:
        self.value = value
        self.expires_at = time.monotonic() + ttl

    @property
    def is_expired(self) -> bool:
        return time.monotonic() >= self.expires_at


class ResultCache:
    """In-memory cache with per-key TTL for tool results.

    Example::

        cache = ResultCache(default_ttl=300)
        result = await cache.get_or_execute(my_tool, url="https://example.com")
        # Second call with same params returns cached value
        result2 = await cache.get_or_execute(my_tool, url="https://example.com")
    """

    def __init__(self, *, default_ttl: float = 300.0, max_size: int = 1024) -> None:
        self._store: dict[str, CacheEntry] = {}
        self.default_ttl = default_ttl
        self.max_size = max_size

    @staticmethod
    def _make_key(tool_name: str, kwargs: dict[str, Any]) -> str:
        """Deterministic cache key from tool name + sorted params."""
        raw = json.dumps({"tool": tool_name, "params": kwargs}, sort_keys=True)
        return hashlib.sha256(raw.encode()).hexdigest()

    def get(self, tool_name: str, **kwargs: Any) -> Any | None:
        """Return a cached result or None if missing / expired."""
        key = self._make_key(tool_name, kwargs)
        entry = self._store.get(key)
        if entry is None or entry.is_expired:
            self._store.pop(key, None)
            return None
        return entry.value

    def put(self, tool_name: str, value: Any, ttl: float | None = None, **kwargs: Any) -> None:
        """Store a result in the cache."""
        if len(self._store) >= self.max_size:
            self._evict()
        key = self._make_key(tool_name, kwargs)
        self._store[key] = CacheEntry(value, ttl if ttl is not None else self.default_ttl)

    async def get_or_execute(
        self,
        tool: BaseTool,
        ttl: float | None = None,
        **kwargs: Any,
    ) -> Any:
        """Return cached result or execute the tool and cache the output."""
        cached = self.get(tool.name, **kwargs)
        if cached is not None:
            return cached
        result = await tool.execute(**kwargs)
        self.put(tool.name, result, ttl=ttl, **kwargs)
        return result

    def invalidate(self, tool_name: str, **kwargs: Any) -> bool:
        """Remove a specific cached entry. Returns True if it existed."""
        key = self._make_key(tool_name, kwargs)
        return self._store.pop(key, None) is not None

    def clear(self) -> None:
        """Remove all cached entries."""
        self._store.clear()

    def _evict(self) -> None:
        """Remove expired entries; if still over max_size, drop oldest."""
        # First pass: remove expired
        expired = [k for k, v in self._store.items() if v.is_expired]
        for k in expired:
            del self._store[k]
        # Second pass: if still over limit, drop entries until under limit
        while len(self._store) >= self.max_size:
            oldest_key = next(iter(self._store))
            del self._store[oldest_key]

    @property
    def size(self) -> int:
        return len(self._store)

    def __repr__(self) -> str:
        return f"<ResultCache size={self.size} ttl={self.default_ttl}>"
