# ---
# entity_id: jadecli-cache-init
# entity_name: JadeCLI Cache Package
# entity_type_id: module
# entity_path: jadecli/cache/__init__.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [TopicLRUCache, parallel_lru_cache, CacheTopic, get_cache_stats]
# entity_dependencies: []
# entity_callers: [workflows, plugins]
# entity_semver_impact: minor
# entity_actors: [dev, claude, parallel_ai]
# ---

"""
Topic-based LRU Cache System for JadeCLI.

Organizes cached results by topic to prevent mixing different data types:
- web_search: Search engine results
- code_analysis: AST parsing, complexity metrics
- llm_response: LLM API responses (Parallel AI, Claude, etc.)
- documentation: Library docs, API references
- review_findings: CodeRabbit, linting results
"""

from jadecli.cache.topic_cache import (
    TopicLRUCache,
    parallel_lru_cache,
    CacheTopic,
    get_cache_stats,
    clear_topic_cache,
    get_topic_cache,
)

__all__ = [
    "TopicLRUCache",
    "parallel_lru_cache",
    "CacheTopic",
    "get_cache_stats",
    "clear_topic_cache",
    "get_topic_cache",
]
