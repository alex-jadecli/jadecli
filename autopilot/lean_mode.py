# ---
# entity_id: autopilot-lean-mode
# entity_name: MCP Lean Mode
# entity_type_id: module
# entity_path: autopilot/lean_mode.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T20:00:00Z
# entity_exports: [LeanModeConfig, MCPToolLoader, MCPMode, ContextEstimator, ensure_mcp_config, validate_mcp_config]
# entity_dependencies: [pydantic, pathlib, json]
# entity_callers: [cycle, cli]
# entity_callees: []
# entity_semver_impact: minor
# entity_breaking_change_risk: low
# entity_actors: [dev, claude]
# ---

"""
MCP Lean Mode - Configurable tool loading for context reduction.

Reduces AI context usage by loading only essential MCP tools.

Modes:
- full: Load all available MCP tools
- lean: Load essential tools only (~50% reduction)
- minimal: Load bare minimum (Read, Write, Bash) (~80% reduction)

Configuration:
    .claude/mcp-config.json
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class MCPMode(str, Enum):
    """MCP tool loading modes."""

    FULL = "full"
    LEAN = "lean"
    MINIMAL = "minimal"


# Default essential tools for lean mode
DEFAULT_ESSENTIAL_TOOLS = [
    "Read",
    "Write",
    "Edit",
    "Bash",
    "Glob",
    "Grep",
    "Task",
    "TaskList",
    "TaskUpdate",
]

# Minimal tools (bare minimum for operation)
MINIMAL_TOOLS = [
    "Read",
    "Write",
    "Bash",
]

# Heavy tools that consume significant context
HEAVY_TOOLS = [
    "WebSearch",
    "WebFetch",
    "NotebookEdit",
    "EnterPlanMode",
    "ExitPlanMode",
    "AskUserQuestion",
    "Skill",
    "KillShell",
    "TaskOutput",
    "TaskCreate",
    "TaskGet",
]

# Estimated token counts per tool (approximate based on actual schema sizes)
# Claude Code tools have verbose schemas - these are realistic estimates
TOOL_TOKEN_ESTIMATES = {
    "Read": 350,
    "Write": 400,
    "Edit": 500,
    "Bash": 1200,  # Bash has extensive documentation
    "Glob": 250,
    "Grep": 400,
    "Task": 1500,  # Task has complex agent descriptions
    "TaskList": 300,
    "TaskUpdate": 400,
    "TaskCreate": 350,
    "TaskGet": 200,
    "TaskOutput": 250,
    "WebSearch": 500,
    "WebFetch": 600,
    "NotebookEdit": 450,
    "EnterPlanMode": 800,
    "ExitPlanMode": 400,
    "AskUserQuestion": 450,
    "Skill": 500,
    "KillShell": 150,
}


class LeanModeConfig(BaseModel):
    """Configuration for MCP lean mode."""

    mode: MCPMode = MCPMode.LEAN
    essential_tools: list[str] = Field(default_factory=lambda: DEFAULT_ESSENTIAL_TOOLS.copy())
    excluded_tools: list[str] = Field(default_factory=list)
    context_budget: int = 10000  # Max tokens for tool schemas

    @classmethod
    def default(cls) -> LeanModeConfig:
        """Create default lean mode config."""
        return cls(
            mode=MCPMode.LEAN,
            essential_tools=DEFAULT_ESSENTIAL_TOOLS.copy(),
        )

    @classmethod
    def from_file(cls, path: Path) -> LeanModeConfig:
        """Load config from JSON file."""
        if not path.exists():
            return cls.default()

        with open(path) as f:
            data = json.load(f)

        return cls(**data)

    @classmethod
    def from_json(cls, json_str: str) -> LeanModeConfig:
        """Load config from JSON string."""
        data = json.loads(json_str)
        return cls(**data)

    def to_json(self) -> str:
        """Serialize config to JSON string."""
        return self.model_dump_json(indent=2)

    def get_excluded_tools(self) -> list[str]:
        """Get list of tools to exclude based on mode."""
        if self.mode == MCPMode.FULL:
            return []
        elif self.mode == MCPMode.MINIMAL:
            # Exclude everything except minimal
            all_tools = set(TOOL_TOKEN_ESTIMATES.keys())
            return list(all_tools - set(MINIMAL_TOOLS))
        else:  # LEAN
            return self.excluded_tools + HEAVY_TOOLS


class MCPToolLoader:
    """Loader that filters MCP tools based on config."""

    def __init__(self, config: LeanModeConfig):
        self.config = config

    def is_full_mode(self) -> bool:
        """Check if running in full mode."""
        return self.config.mode == MCPMode.FULL

    def get_tools_to_load(self) -> list[str]:
        """Get list of tools to load based on mode."""
        if self.config.mode == MCPMode.FULL:
            return list(TOOL_TOKEN_ESTIMATES.keys())
        elif self.config.mode == MCPMode.MINIMAL:
            return MINIMAL_TOOLS.copy()
        else:  # LEAN
            return self.config.essential_tools.copy()

    def should_load_tool(self, tool_name: str) -> bool:
        """Check if a specific tool should be loaded."""
        tools_to_load = self.get_tools_to_load()
        return tool_name in tools_to_load

    def get_context_estimate(self) -> int:
        """Estimate context tokens for loaded tools."""
        tools = self.get_tools_to_load()
        return sum(TOOL_TOKEN_ESTIMATES.get(t, 200) for t in tools)


class ContextEstimator:
    """Estimate context usage for different modes."""

    def estimate_tool_context(self, mode: str = "full") -> int:
        """Estimate token usage for tool schemas."""
        if mode == "full":
            return sum(TOOL_TOKEN_ESTIMATES.values())
        elif mode == "lean":
            return sum(TOOL_TOKEN_ESTIMATES.get(t, 200) for t in DEFAULT_ESSENTIAL_TOOLS)
        else:  # minimal
            return sum(TOOL_TOKEN_ESTIMATES.get(t, 200) for t in MINIMAL_TOOLS)

    def calculate_reduction(self, from_mode: str, to_mode: str) -> float:
        """Calculate percentage reduction between modes."""
        from_tokens = self.estimate_tool_context(from_mode)
        to_tokens = self.estimate_tool_context(to_mode)
        return (from_tokens - to_tokens) / from_tokens if from_tokens > 0 else 0

    def generate_report(self) -> str:
        """Generate context usage report."""
        full = self.estimate_tool_context("full")
        lean = self.estimate_tool_context("lean")
        minimal = self.estimate_tool_context("minimal")

        reduction_lean = self.calculate_reduction("full", "lean")
        reduction_minimal = self.calculate_reduction("full", "minimal")

        return f"""
╔══════════════════════════════════════════════════════════════════════╗
║                    MCP CONTEXT USAGE REPORT                          ║
╠══════════════════════════════════════════════════════════════════════╣
║  Mode      │ Estimated Tokens │ Tools Loaded │ Reduction from Full   ║
╠════════════╪══════════════════╪══════════════╪═══════════════════════╣
║  Full      │ {full:>16} │ {len(TOOL_TOKEN_ESTIMATES):>12} │ -                     ║
║  Lean      │ {lean:>16} │ {len(DEFAULT_ESSENTIAL_TOOLS):>12} │ {reduction_lean*100:>6.1f}% savings       ║
║  Minimal   │ {minimal:>16} │ {len(MINIMAL_TOOLS):>12} │ {reduction_minimal*100:>6.1f}% savings       ║
╚══════════════════════════════════════════════════════════════════════╝

Recommendation: Use 'lean' mode for most development tasks.
"""


@dataclass
class ValidationResult:
    """Result from config validation."""

    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def ensure_mcp_config(path: Path) -> None:
    """Ensure MCP config file exists, create default if missing."""
    path.parent.mkdir(parents=True, exist_ok=True)

    if not path.exists():
        config = LeanModeConfig.default()
        with open(path, "w") as f:
            f.write(config.to_json())


def validate_mcp_config(path: Path) -> ValidationResult:
    """Validate MCP config file."""
    errors = []
    warnings = []

    if not path.exists():
        return ValidationResult(valid=False, errors=["Config file does not exist"])

    try:
        with open(path) as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        return ValidationResult(valid=False, errors=[f"Invalid JSON: {e}"])

    # Validate mode
    mode = data.get("mode", "lean")
    valid_modes = [m.value for m in MCPMode]
    if mode not in valid_modes:
        errors.append(f"Invalid mode '{mode}'. Must be one of: {valid_modes}")

    # Validate essential_tools
    essential = data.get("essential_tools", [])
    if not isinstance(essential, list):
        errors.append("essential_tools must be a list")

    # Warn about unknown tools
    known_tools = set(TOOL_TOKEN_ESTIMATES.keys())
    for tool in essential:
        if tool not in known_tools:
            warnings.append(f"Unknown tool: {tool}")

    return ValidationResult(
        valid=len(errors) == 0,
        errors=errors,
        warnings=warnings,
    )
