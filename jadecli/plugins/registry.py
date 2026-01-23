# ---
# entity_id: jadecli-plugin-registry
# entity_name: Plugin Registry
# entity_type_id: module
# entity_path: jadecli/plugins/registry.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [PluginRegistry, PluginConfig]
# entity_dependencies: [pydantic]
# entity_callers: [cli, plugins]
# entity_semver_impact: minor
# entity_actors: [dev, claude]
# ---

"""
Plugin Registry for JadeCLI.

Manages Claude Code plugin configurations and integrations.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class PluginStatus(str, Enum):
    """Plugin installation status."""

    NOT_INSTALLED = "not_installed"
    INSTALLED = "installed"
    ENABLED = "enabled"
    DISABLED = "disabled"


class PluginConfig(BaseModel):
    """Configuration for a plugin."""

    name: str
    package: str
    version: str | None = None
    description: str = ""
    status: PluginStatus = PluginStatus.NOT_INSTALLED
    commands: list[str] = Field(default_factory=list)
    agents: list[str] = Field(default_factory=list)
    mcp_server: str | None = None
    config: dict[str, Any] = Field(default_factory=dict)


# Known plugins from research
KNOWN_PLUGINS: dict[str, PluginConfig] = {
    "context7": PluginConfig(
        name="context7",
        package="upstash/context7-mcp",
        version="2.1.0",
        description="Documentation lookup from source repos",
        commands=["/context7:docs"],
        agents=["docs-researcher"],
        mcp_server="https://mcp.context7.com/mcp",
    ),
    "context-management": PluginConfig(
        name="context-management",
        package="wshobson/agents",
        version="1.2.0",
        description="Context persistence and restoration",
        commands=["/context-restore", "/context-save"],
        agents=["context-manager"],
    ),
    "code-refactoring": PluginConfig(
        name="code-refactoring",
        package="wshobson/agents",
        version="1.2.0",
        description="SOLID principles and tech debt analysis",
        commands=["/refactor-clean", "/tech-debt"],
        agents=[],
    ),
    "coderabbit": PluginConfig(
        name="coderabbit",
        package="coderabbitai/claude-plugin",
        description="AI-powered code review",
        commands=["/coderabbit:review"],
        agents=[],
    ),
}


@dataclass
class PluginRegistry:
    """
    Registry of available and installed plugins.

    Manages plugin configuration and integration with JadeCLI.
    """

    plugins: dict[str, PluginConfig] = field(default_factory=dict)

    def __post_init__(self) -> None:
        # Initialize with known plugins
        for name, config in KNOWN_PLUGINS.items():
            if name not in self.plugins:
                self.plugins[name] = config

    def get_plugin(self, name: str) -> PluginConfig | None:
        """Get plugin configuration by name."""
        return self.plugins.get(name)

    def list_installed(self) -> list[PluginConfig]:
        """List installed plugins."""
        return [p for p in self.plugins.values() if p.status in (PluginStatus.INSTALLED, PluginStatus.ENABLED)]

    def list_available(self) -> list[PluginConfig]:
        """List all available plugins."""
        return list(self.plugins.values())

    def get_install_command(self, name: str) -> str | None:
        """Get command to install a plugin."""
        plugin = self.get_plugin(name)
        if not plugin:
            return None

        if plugin.mcp_server:
            return f"claude mcp add --transport http {name} {plugin.mcp_server}"
        else:
            return f"/plugin marketplace add {plugin.package}\n/plugin install {name}"

    def get_plugin_commands(self) -> dict[str, list[str]]:
        """Get all commands from all plugins."""
        return {p.name: p.commands for p in self.plugins.values() if p.commands}

    def generate_config(self) -> dict[str, Any]:
        """Generate plugin configuration for .claude/settings.json."""
        plugins_config = {}

        for plugin in self.list_installed():
            plugins_config[plugin.name] = {
                "enabled": plugin.status == PluginStatus.ENABLED,
                "version": plugin.version,
                "config": plugin.config,
            }

        return {"plugins": plugins_config}
