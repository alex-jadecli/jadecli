# ---
# entity_id: jadecli-topic-cache
# entity_name: Topic-Based LRU Cache
# entity_type_id: module
# entity_path: jadecli/cache/topic_cache.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [TopicLRUCache, parallel_lru_cache, CacheTopic, get_cache_stats]
# entity_dependencies: [functools, threading, hashlib, pydantic]
# entity_callers: [parallel_ai, workflows]
# entity_semver_impact: minor
# entity_actors: [dev, claude, parallel_ai]
# ---

"""
Topic-based LRU Cache with Parallel AI structured output support.

Separates cached data by topic to prevent cross-contamination:
- web_search results never mix with code_analysis
- llm_response caches are isolated per model/provider
- review_findings are kept separate from documentation

Thread-safe implementation with statistics tracking.
"""

from __future__ import annotations

import functools
import hashlib
import json
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Callable, Generic, TypeVar

from pydantic import BaseModel, Field


class CacheTopic(str, Enum):
    """Cache topic categories to organize cached data."""

    # Search and web data
    WEB_SEARCH = "web_search"
    DOCUMENTATION = "documentation"

    # Code analysis
    CODE_ANALYSIS = "code_analysis"
    AST_CACHE = "ast_cache"
    COMPLEXITY_METRICS = "complexity_metrics"

    # LLM responses
    LLM_RESPONSE = "llm_response"
    PARALLEL_AI = "parallel_ai"
    CLAUDE_RESPONSE = "claude_response"

    # Review and quality
    REVIEW_FINDINGS = "review_findings"
    CODERABBIT = "coderabbit"
    LINT_RESULTS = "lint_results"

    # Build and diagnostics
    BUILD_DIAGNOSTICS = "build_diagnostics"
    TEST_RESULTS = "test_results"

    # Context management
    CONTEXT_RESTORE = "context_restore"
    REFACTOR_SUGGESTIONS = "refactor_suggestions"


@dataclass
class CacheEntry:
    """Single cache entry with metadata."""

    value: Any
    created_at: datetime = field(default_factory=datetime.now)
    access_count: int = 0
    last_accessed: datetime = field(default_factory=datetime.now)
    ttl_seconds: int | None = None

    def is_expired(self) -> bool:
        """Check if entry has expired based on TTL."""
        if self.ttl_seconds is None:
            return False
        age = (datetime.now() - self.created_at).total_seconds()
        return age > self.ttl_seconds


@dataclass
class CacheStats:
    """Statistics for a cache topic."""

    hits: int = 0
    misses: int = 0
    evictions: int = 0
    current_size: int = 0
    max_size: int = 0
    total_access_time_ms: float = 0.0

    @property
    def hit_rate(self) -> float:
        """Calculate cache hit rate."""
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0.0


class TopicLRUCache(Generic[TypeVar("T")]):
    """
    Thread-safe LRU cache organized by topic.

    Each topic maintains its own cache with:
    - Configurable max size
    - Optional TTL per entry
    - Access statistics
    - Thread-safe operations
    """

    def __init__(self, topic: CacheTopic, maxsize: int = 128, default_ttl: int | None = None):
        self.topic = topic
        self.maxsize = maxsize
        self.default_ttl = default_ttl
        self._cache: OrderedDict[str, CacheEntry] = OrderedDict()
        self._lock = threading.RLock()
        self._stats = CacheStats(max_size=maxsize)

    def _make_key(self, *args: Any, **kwargs: Any) -> str:
        """Create deterministic cache key from arguments."""
        key_data = json.dumps({"args": args, "kwargs": kwargs}, sort_keys=True, default=str)
        return hashlib.sha256(key_data.encode()).hexdigest()[:16]

    def get(self, key: str) -> tuple[bool, Any]:
        """Get value from cache. Returns (hit, value)."""
        start = time.perf_counter()

        with self._lock:
            if key not in self._cache:
                self._stats.misses += 1
                return False, None

            entry = self._cache[key]

            # Check TTL
            if entry.is_expired():
                del self._cache[key]
                self._stats.misses += 1
                self._stats.evictions += 1
                return False, None

            # Move to end (most recently used)
            self._cache.move_to_end(key)
            entry.access_count += 1
            entry.last_accessed = datetime.now()

            self._stats.hits += 1
            self._stats.total_access_time_ms += (time.perf_counter() - start) * 1000

            return True, entry.value

    def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        """Set value in cache with optional TTL override."""
        with self._lock:
            # Evict oldest if at capacity
            while len(self._cache) >= self.maxsize:
                oldest_key = next(iter(self._cache))
                del self._cache[oldest_key]
                self._stats.evictions += 1

            self._cache[key] = CacheEntry(
                value=value,
                ttl_seconds=ttl if ttl is not None else self.default_ttl,
            )
            self._stats.current_size = len(self._cache)

    def clear(self) -> int:
        """Clear all entries. Returns count of cleared items."""
        with self._lock:
            count = len(self._cache)
            self._cache.clear()
            self._stats.current_size = 0
            return count

    def get_stats(self) -> CacheStats:
        """Get cache statistics."""
        with self._lock:
            self._stats.current_size = len(self._cache)
            return self._stats


# Global topic cache registry
_topic_caches: dict[CacheTopic, TopicLRUCache] = {}
_registry_lock = threading.Lock()


def get_topic_cache(
    topic: CacheTopic,
    maxsize: int = 128,
    default_ttl: int | None = None,
) -> TopicLRUCache:
    """Get or create a topic-specific cache."""
    with _registry_lock:
        if topic not in _topic_caches:
            _topic_caches[topic] = TopicLRUCache(
                topic=topic,
                maxsize=maxsize,
                default_ttl=default_ttl,
            )
        return _topic_caches[topic]


def clear_topic_cache(topic: CacheTopic) -> int:
    """Clear a specific topic cache. Returns items cleared."""
    with _registry_lock:
        if topic in _topic_caches:
            return _topic_caches[topic].clear()
        return 0


def get_cache_stats() -> dict[str, CacheStats]:
    """Get statistics for all topic caches."""
    with _registry_lock:
        return {topic.value: cache.get_stats() for topic, cache in _topic_caches.items()}


def parallel_lru_cache(
    topic: CacheTopic,
    maxsize: int = 128,
    ttl: int | None = None,
) -> Callable:
    """
    Decorator for topic-based LRU caching with Parallel AI integration.

    Usage:
        @parallel_lru_cache(CacheTopic.CODE_ANALYSIS)
        def analyze_code(source: str) -> AnalysisResult:
            ...

        @parallel_lru_cache(CacheTopic.LLM_RESPONSE, ttl=3600)
        async def query_llm(prompt: str) -> str:
            ...
    """

    def decorator(func: Callable) -> Callable:
        cache = get_topic_cache(topic, maxsize=maxsize, default_ttl=ttl)

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            key = cache._make_key(*args, **kwargs)
            hit, value = cache.get(key)

            if hit:
                return value

            result = func(*args, **kwargs)
            cache.set(key, result)
            return result

        @functools.wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            key = cache._make_key(*args, **kwargs)
            hit, value = cache.get(key)

            if hit:
                return value

            result = await func(*args, **kwargs)
            cache.set(key, result)
            return result

        # Return appropriate wrapper based on function type
        import asyncio

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return wrapper

    return decorator


# Pydantic models for structured cache output (Parallel AI integration)


class CacheEntryModel(BaseModel):
    """Structured cache entry for Parallel AI output."""

    key: str
    topic: str
    value_type: str
    created_at: datetime
    last_accessed: datetime
    access_count: int
    is_expired: bool
    ttl_remaining_seconds: float | None = None


class CacheTopicReport(BaseModel):
    """Structured report for a cache topic."""

    topic: str
    current_size: int
    max_size: int
    hit_rate: float
    total_hits: int
    total_misses: int
    evictions: int
    avg_access_time_ms: float


class CacheSystemReport(BaseModel):
    """Full cache system report for Parallel AI structured output."""

    generated_at: datetime = Field(default_factory=datetime.now)
    total_topics: int
    total_entries: int
    topics: list[CacheTopicReport]
    recommendations: list[str] = Field(default_factory=list)


def generate_cache_report() -> CacheSystemReport:
    """Generate structured cache report for Parallel AI consumption."""
    stats = get_cache_stats()
    topics = []
    total_entries = 0
    recommendations = []

    for topic_name, topic_stats in stats.items():
        total_entries += topic_stats.current_size

        avg_access = (
            topic_stats.total_access_time_ms / (topic_stats.hits + topic_stats.misses)
            if (topic_stats.hits + topic_stats.misses) > 0
            else 0.0
        )

        topics.append(
            CacheTopicReport(
                topic=topic_name,
                current_size=topic_stats.current_size,
                max_size=topic_stats.max_size,
                hit_rate=topic_stats.hit_rate,
                total_hits=topic_stats.hits,
                total_misses=topic_stats.misses,
                evictions=topic_stats.evictions,
                avg_access_time_ms=avg_access,
            )
        )

        # Generate recommendations
        if topic_stats.hit_rate < 0.5 and topic_stats.hits + topic_stats.misses > 10:
            recommendations.append(
                f"Low hit rate ({topic_stats.hit_rate:.1%}) for {topic_name}. "
                "Consider increasing cache size or TTL."
            )

        if topic_stats.evictions > topic_stats.hits:
            recommendations.append(
                f"High eviction rate for {topic_name}. Consider increasing maxsize."
            )

    return CacheSystemReport(
        total_topics=len(stats),
        total_entries=total_entries,
        topics=topics,
        recommendations=recommendations,
    )
