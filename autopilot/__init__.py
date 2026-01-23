# ---
# entity_id: autopilot-init
# entity_name: Autopilot Package Init
# entity_type_id: module
# entity_path: autopilot/__init__.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T20:00:00Z
# entity_exports: [AutopilotCycle, RedPhase, GreenPhase, CommitPhase, LeanModeConfig, MCPToolLoader]
# entity_dependencies: []
# entity_callers: [cli, claude]
# entity_callees: [cycle, lean_mode, integrations]
# entity_semver_impact: minor
# entity_actors: [dev, claude]
# ---

"""
Autopilot - Autonomous TDD with RED-GREEN-COMMIT cycles.

Features:
- `tm autopilot`: Run autonomous TDD cycles
- Lean mode: 80% context reduction via MCP tool filtering
- CodeRabbit integration: Automated code review

Usage:
    from autopilot import AutopilotCycle

    cycle = AutopilotCycle(
        feature_name="user_auth",
        feature_spec="Users can login with email and password",
    )
    result = await cycle.run()
"""

from autopilot.cycle import (
    AutopilotCycle,
    RedPhase,
    GreenPhase,
    CommitPhase,
    CycleResult,
)
from autopilot.lean_mode import (
    LeanModeConfig,
    MCPToolLoader,
    MCPMode,
    ContextEstimator,
)

__all__ = [
    # Cycle
    "AutopilotCycle",
    "RedPhase",
    "GreenPhase",
    "CommitPhase",
    "CycleResult",
    # Lean mode
    "LeanModeConfig",
    "MCPToolLoader",
    "MCPMode",
    "ContextEstimator",
]
