# ---
# entity_id: jadecli-plugins-init
# entity_name: JadeCLI Plugins Package
# entity_type_id: module
# entity_path: jadecli/plugins/__init__.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [PluginRegistry, Context7Integration, ContextManagement, CodeRefactoring]
# entity_dependencies: []
# entity_callers: [cli]
# entity_semver_impact: minor
# entity_actors: [dev, claude]
# ---

"""
JadeCLI Plugin Integrations.

Integrates with Claude Code plugins:
- context7: Documentation lookup from source repos
- context-management: Context persistence and restoration
- code-refactoring: SOLID principles and tech debt analysis

Also integrates with MCP servers for enhanced capabilities.
"""

from jadecli.plugins.registry import PluginRegistry, PluginConfig
from jadecli.plugins.context7 import Context7Integration
from jadecli.plugins.context_management import ContextManagement
from jadecli.plugins.code_refactoring import CodeRefactoring

__all__ = [
    "PluginRegistry",
    "PluginConfig",
    "Context7Integration",
    "ContextManagement",
    "CodeRefactoring",
]
