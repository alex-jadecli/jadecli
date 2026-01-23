# ---
# entity_id: test-lean-mode
# entity_name: Lean Mode Tests
# entity_type_id: module
# entity_path: tests/autopilot/test_lean_mode.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T20:00:00Z
# entity_exports: [TestLeanModeConfig, TestMCPToolLoader, TestContextReduction]
# entity_dependencies: [pytest, autopilot.lean_mode]
# entity_callers: [pytest]
# entity_callees: [LeanModeConfig, MCPToolLoader]
# entity_semver_impact: minor
# entity_test_coverage: autopilot.lean_mode
# entity_tdd_cycle: red-green-refactor
# entity_actors: [dev, claude]
# ---

"""
TDD Tests for MCP Lean Mode - configurable tool loading.

Lean mode reduces AI context usage by loading only essential MCP tools.
- Lean: ~50% reduction (9 essential tools)
- Minimal: ~80% reduction (3 bare minimum tools)
"""

import pytest
from pathlib import Path
import json


class TestLeanModeConfig:
    """Tests for lean mode configuration."""

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_lean_mode_config_loads_from_file(self):
        """RED: LeanModeConfig should load from .claude/mcp-config.json."""
        from autopilot.lean_mode import LeanModeConfig

        config = LeanModeConfig.from_file(Path(".claude/mcp-config.json"))

        assert config is not None
        assert hasattr(config, "mode")
        assert hasattr(config, "essential_tools")

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_lean_mode_config_modes(self):
        """RED: Config should support 'full', 'lean', and 'minimal' modes."""
        from autopilot.lean_mode import LeanModeConfig, MCPMode

        assert MCPMode.FULL.value == "full"
        assert MCPMode.LEAN.value == "lean"
        assert MCPMode.MINIMAL.value == "minimal"

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_lean_mode_default_essential_tools(self):
        """RED: Lean mode should have sensible default essential tools."""
        from autopilot.lean_mode import LeanModeConfig

        config = LeanModeConfig.default()

        # Essential tools for development
        essential = config.essential_tools

        assert "read" in essential or "Read" in essential
        assert "write" in essential or "Write" in essential
        assert "bash" in essential or "Bash" in essential
        assert "glob" in essential or "Glob" in essential
        assert "grep" in essential or "Grep" in essential

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_lean_mode_excludes_heavy_tools(self):
        """RED: Lean mode should exclude heavy/rarely-used tools."""
        from autopilot.lean_mode import LeanModeConfig

        config = LeanModeConfig.default()
        config.mode = "lean"

        excluded = config.get_excluded_tools()

        # Heavy tools that consume context
        assert len(excluded) > 0

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_config_serialization(self):
        """RED: Config should serialize to/from JSON."""
        from autopilot.lean_mode import LeanModeConfig

        config = LeanModeConfig.default()
        config.mode = "lean"

        json_str = config.to_json()
        loaded = LeanModeConfig.from_json(json_str)

        assert loaded.mode == config.mode
        assert loaded.essential_tools == config.essential_tools


class TestMCPToolLoader:
    """Tests for MCP tool loading based on mode."""

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_tool_loader_full_mode(self):
        """RED: Full mode should load all available tools."""
        from autopilot.lean_mode import MCPToolLoader, LeanModeConfig

        config = LeanModeConfig.default()
        config.mode = "full"

        loader = MCPToolLoader(config)
        tools = loader.get_tools_to_load()

        # Full mode loads everything
        assert loader.is_full_mode()

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_tool_loader_lean_mode(self):
        """RED: Lean mode should load only essential tools."""
        from autopilot.lean_mode import MCPToolLoader, LeanModeConfig

        config = LeanModeConfig.default()
        config.mode = "lean"

        loader = MCPToolLoader(config)
        tools = loader.get_tools_to_load()

        # Lean mode loads subset
        assert len(tools) < 20  # Much fewer than full
        assert len(tools) >= 5  # But still has essentials

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_tool_loader_minimal_mode(self):
        """RED: Minimal mode should load bare minimum tools."""
        from autopilot.lean_mode import MCPToolLoader, LeanModeConfig

        config = LeanModeConfig.default()
        config.mode = "minimal"

        loader = MCPToolLoader(config)
        tools = loader.get_tools_to_load()

        # Minimal mode - just read/write/bash
        assert len(tools) <= 5

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_tool_loader_custom_tools(self):
        """RED: Loader should support custom tool lists."""
        from autopilot.lean_mode import MCPToolLoader, LeanModeConfig

        config = LeanModeConfig.default()
        config.mode = "lean"
        config.essential_tools = ["Read", "Write", "Edit", "Bash"]

        loader = MCPToolLoader(config)
        tools = loader.get_tools_to_load()

        assert set(tools) == {"Read", "Write", "Edit", "Bash"}


class TestContextReduction:
    """Tests for context usage reduction."""

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_context_estimation_full(self):
        """RED: Full mode context usage estimation."""
        from autopilot.lean_mode import ContextEstimator

        estimator = ContextEstimator()
        full_tokens = estimator.estimate_tool_context(mode="full")

        # Full mode uses significant context
        assert full_tokens > 5000

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_context_estimation_lean(self):
        """RED: Lean mode should use significantly less context than full."""
        from autopilot.lean_mode import ContextEstimator

        estimator = ContextEstimator()
        full_tokens = estimator.estimate_tool_context(mode="full")
        lean_tokens = estimator.estimate_tool_context(mode="lean")

        reduction = (full_tokens - lean_tokens) / full_tokens

        # Should achieve meaningful reduction (40-60% with 9 essential tools)
        # The 80% claim applies when comparing full to minimal (3 tools)
        assert reduction >= 0.40  # At least 40% reduction in lean
        assert reduction <= 0.80  # But keeps essential tools

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_context_report(self):
        """RED: Should generate context usage report."""
        from autopilot.lean_mode import ContextEstimator

        estimator = ContextEstimator()
        report = estimator.generate_report()

        assert "full" in report.lower()
        assert "lean" in report.lower()
        assert "reduction" in report.lower() or "savings" in report.lower()


class TestMCPConfigFile:
    """Tests for .claude/mcp-config.json file handling."""

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_config_file_creation(self, tmp_path):
        """RED: Should create default config file if missing."""
        from autopilot.lean_mode import ensure_mcp_config

        config_path = tmp_path / ".claude" / "mcp-config.json"

        ensure_mcp_config(config_path)

        assert config_path.exists()
        with open(config_path) as f:
            data = json.load(f)
        assert "mode" in data
        assert "essential_tools" in data

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_config_file_schema(self, tmp_path):
        """RED: Config file should follow expected schema."""
        from autopilot.lean_mode import validate_mcp_config

        config = {
            "mode": "lean",
            "essential_tools": ["Read", "Write", "Bash"],
            "excluded_tools": ["WebSearch"],
            "context_budget": 10000,
        }

        config_path = tmp_path / "mcp-config.json"
        with open(config_path, "w") as f:
            json.dump(config, f)

        result = validate_mcp_config(config_path)

        assert result.valid
        assert len(result.errors) == 0

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_config_file_invalid_mode(self, tmp_path):
        """RED: Should reject invalid mode values."""
        from autopilot.lean_mode import validate_mcp_config

        config = {
            "mode": "invalid_mode",
            "essential_tools": [],
        }

        config_path = tmp_path / "mcp-config.json"
        with open(config_path, "w") as f:
            json.dump(config, f)

        result = validate_mcp_config(config_path)

        assert not result.valid
        assert any("mode" in e.lower() for e in result.errors)


class TestAutopilotLeanIntegration:
    """Tests for autopilot + lean mode integration."""

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_autopilot_uses_lean_mode(self):
        """RED: Autopilot should use lean mode by default."""
        from autopilot.cycle import AutopilotCycle
        from autopilot.lean_mode import MCPMode

        cycle = AutopilotCycle(
            feature_name="test",
            feature_spec="Test feature",
            target_dir=Path("/tmp/test"),
        )

        # Default should be lean for efficiency
        assert cycle.mcp_mode == MCPMode.LEAN

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_autopilot_respects_mode_override(self):
        """RED: Autopilot should respect explicit mode override."""
        from autopilot.cycle import AutopilotCycle
        from autopilot.lean_mode import MCPMode

        cycle = AutopilotCycle(
            feature_name="test",
            feature_spec="Test feature",
            target_dir=Path("/tmp/test"),
            mcp_mode=MCPMode.FULL,
        )

        assert cycle.mcp_mode == MCPMode.FULL
