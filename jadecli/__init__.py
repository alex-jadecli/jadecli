# ---
# entity_id: jadecli-init
# entity_name: JadeCLI Package
# entity_type_id: module
# entity_path: jadecli/__init__.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [cache, build, workflows, plugins]
# entity_dependencies: []
# entity_callers: [cli]
# entity_semver_impact: minor
# entity_actors: [dev, claude]
# ---

"""
JadeCLI - Modern Development Toolkit with AI-First Workflows.

Foundation for jade-ide (VS Code fork) and jade-cli development.

Features:
- Topic-based LRU caching with Parallel AI integration
- Non-blocking build diagnostics with priority grouping
- CodeRabbit + Taskmaster workflow chains
- Conventional commits with semver releases
- Claude plugin integrations (Context7, context-management, code-refactoring)

Usage:
    from jadecli.cache import parallel_lru_cache, CacheTopic
    from jadecli.build import run_build
    from jadecli.workflows import PRReviewWorkflow
    from jadecli.plugins import PluginRegistry

Example:
    # Cache by topic
    @parallel_lru_cache(CacheTopic.CODE_ANALYSIS)
    def analyze_code(source: str) -> dict:
        ...

    # Run build with diagnostics
    result = run_build(include_coderabbit=True)
    if result.should_proceed:
        # Ready for commit

    # Full PR review chain
    workflow = PRReviewWorkflow()
    result = workflow.full_review_chain(base_branch="main")
"""

__version__ = "0.1.0"

# Re-export main components
from jadecli import cache
from jadecli import build
from jadecli import workflows
from jadecli import plugins
from jadecli.settings import Settings, get_settings, reload_settings

__all__ = [
    "__version__",
    "cache",
    "build",
    "workflows",
    "plugins",
    "Settings",
    "get_settings",
    "reload_settings",
]
