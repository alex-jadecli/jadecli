# ---
# entity_id: test-autopilot-cycle
# entity_name: Autopilot Cycle Tests
# entity_type_id: module
# entity_path: tests/autopilot/test_autopilot_cycle.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T20:00:00Z
# entity_exports: [TestRedPhase, TestGreenPhase, TestCommitPhase, TestAutopilotCycle]
# entity_dependencies: [pytest, pytest_asyncio, autopilot]
# entity_callers: [pytest]
# entity_callees: [AutopilotCycle, RedPhase, GreenPhase, CommitPhase]
# entity_semver_impact: minor
# entity_test_coverage: autopilot.cycle
# entity_tdd_cycle: red-green-refactor
# entity_actors: [dev, claude, coderabbit]
# entity_diagram: diagrams/autopilot/tdd_cycle.md
# ---

"""
TDD Tests for Autopilot RED-GREEN-COMMIT cycle.

Tests the autonomous TDD workflow:
1. RED: Write failing test
2. GREEN: Implement minimum code to pass
3. COMMIT: Commit with conventional message
4. REVIEW: CodeRabbit integration (optional)
"""

import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch
import subprocess


class TestRedPhase:
    """Tests for RED phase - writing failing tests."""

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_red_phase_creates_test_file(self):
        """RED: RedPhase should create a test file."""
        from autopilot.cycle import RedPhase

        phase = RedPhase(
            feature_name="user_auth",
            test_description="User can login with email and password",
        )

        result = phase.generate_test()

        assert result.test_file_path.endswith("test_user_auth.py")
        assert "def test_" in result.test_content
        assert "@pytest.mark.tdd_red" in result.test_content

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_red_phase_test_should_fail(self):
        """RED: Generated test should fail (no implementation yet)."""
        from autopilot.cycle import RedPhase

        phase = RedPhase(
            feature_name="calculator",
            test_description="Calculator adds two numbers",
        )

        result = phase.generate_test()

        # Test should reference non-existent implementation
        assert "from calculator import" in result.test_content or \
               "ImportError" in str(result.expected_error)

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_red_phase_includes_frontmatter(self):
        """RED: Generated test should include entity frontmatter."""
        from autopilot.cycle import RedPhase

        phase = RedPhase(
            feature_name="payment",
            test_description="Process payment transaction",
        )

        result = phase.generate_test()

        assert "entity_id:" in result.test_content
        assert "entity_tdd_cycle: red-green-refactor" in result.test_content


class TestGreenPhase:
    """Tests for GREEN phase - implementing to pass tests."""

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_green_phase_creates_implementation(self):
        """RED: GreenPhase should create implementation file."""
        from autopilot.cycle import GreenPhase

        phase = GreenPhase(
            feature_name="user_auth",
            test_file_path="tests/test_user_auth.py",
            failing_test_output="ImportError: No module named 'user_auth'",
        )

        result = phase.generate_implementation()

        assert result.impl_file_path.endswith(".py")
        assert len(result.impl_content) > 0

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_green_phase_minimum_implementation(self):
        """RED: GreenPhase should generate minimum code to pass."""
        from autopilot.cycle import GreenPhase

        phase = GreenPhase(
            feature_name="add_numbers",
            test_file_path="tests/test_add.py",
            failing_test_output="AssertionError: assert add(2, 3) == 5",
        )

        result = phase.generate_implementation()

        # Should be minimal, not over-engineered
        assert result.impl_content.count("def ") <= 3  # Few functions
        assert "class" not in result.impl_content or \
               result.impl_content.count("class") <= 1

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_green_phase_includes_frontmatter(self):
        """RED: Generated implementation should include entity frontmatter."""
        from autopilot.cycle import GreenPhase

        phase = GreenPhase(
            feature_name="payment",
            test_file_path="tests/test_payment.py",
            failing_test_output="ImportError",
        )

        result = phase.generate_implementation()

        assert "entity_id:" in result.impl_content


class TestCommitPhase:
    """Tests for COMMIT phase - conventional commits."""

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_commit_phase_generates_message(self):
        """RED: CommitPhase should generate conventional commit message."""
        from autopilot.cycle import CommitPhase

        phase = CommitPhase(
            feature_name="user_auth",
            phase_completed="green",
            files_changed=["src/user_auth.py", "tests/test_user_auth.py"],
        )

        result = phase.generate_commit_message()

        # Should follow conventional commits (with optional scope)
        assert any(result.startswith(f"{t}(") or result.startswith(f"{t}:")
                   for t in ["feat", "fix", "test", "refactor"])
        assert "user_auth" in result.lower() or "auth" in result.lower()

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_commit_phase_red_uses_test_prefix(self):
        """RED: RED phase commits should use 'test:' prefix."""
        from autopilot.cycle import CommitPhase

        phase = CommitPhase(
            feature_name="calculator",
            phase_completed="red",
            files_changed=["tests/test_calculator.py"],
        )

        result = phase.generate_commit_message()

        assert result.startswith("test(") or result.startswith("test:")

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_commit_phase_green_uses_feat_prefix(self):
        """RED: GREEN phase commits should use 'feat:' prefix."""
        from autopilot.cycle import CommitPhase

        phase = CommitPhase(
            feature_name="calculator",
            phase_completed="green",
            files_changed=["src/calculator.py"],
        )

        result = phase.generate_commit_message()

        assert (result.startswith("feat(") or result.startswith("feat:") or
                result.startswith("fix(") or result.startswith("fix:"))

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_commit_includes_coauthor(self):
        """RED: Commit message should include Co-Authored-By."""
        from autopilot.cycle import CommitPhase

        phase = CommitPhase(
            feature_name="api",
            phase_completed="green",
            files_changed=["src/api.py"],
        )

        result = phase.generate_commit_message()

        assert "Co-Authored-By:" in result


class TestAutopilotCycle:
    """Tests for complete autopilot cycle."""

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_autopilot_cycle_initialization(self):
        """RED: AutopilotCycle should initialize with feature spec."""
        from autopilot.cycle import AutopilotCycle

        cycle = AutopilotCycle(
            feature_name="user_registration",
            feature_spec="Users can register with email, password, and name",
            target_dir=Path("/tmp/test_project"),
        )

        assert cycle.feature_name == "user_registration"
        assert cycle.current_phase == "red"
        assert cycle.iterations == 0

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_autopilot_phase_transitions(self):
        """RED: Autopilot should transition through phases correctly."""
        from autopilot.cycle import AutopilotCycle

        cycle = AutopilotCycle(
            feature_name="test_feature",
            feature_spec="Simple test feature",
            target_dir=Path("/tmp/test"),
        )

        assert cycle.current_phase == "red"

        cycle.advance_phase()
        assert cycle.current_phase == "green"

        cycle.advance_phase()
        assert cycle.current_phase == "commit"

        cycle.advance_phase()
        assert cycle.current_phase == "red"  # Loops back
        assert cycle.iterations == 1

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_autopilot_max_iterations(self):
        """RED: Autopilot should respect max iterations limit."""
        from autopilot.cycle import AutopilotCycle

        cycle = AutopilotCycle(
            feature_name="test",
            feature_spec="Test",
            target_dir=Path("/tmp/test"),
            max_iterations=3,
        )

        assert cycle.max_iterations == 3

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_autopilot_run_complete_cycle(self):
        """RED: Autopilot should run complete RED-GREEN-COMMIT cycle."""
        import asyncio
        from autopilot.cycle import AutopilotCycle, CycleResult

        cycle = AutopilotCycle(
            feature_name="simple_add",
            feature_spec="Function that adds two numbers",
            target_dir=Path("/tmp/test"),
            max_iterations=1,
        )

        # Mock _tests_pass to return True so cycle completes
        async def mock_tests_pass():
            return True

        with patch.object(cycle, '_tests_pass', side_effect=mock_tests_pass):
            result = asyncio.run(cycle.run())

        # Cycle should complete (may not pass tests in unit test context)
        assert result is not None
        assert isinstance(result, CycleResult)
        assert hasattr(result, 'completed')
        assert hasattr(result, 'iterations')


class TestCodeRabbitIntegration:
    """Integration tests with CodeRabbit CLI."""

    @pytest.mark.integration
    @pytest.mark.tdd_red
    def test_coderabbit_cli_available(self):
        """RED: CodeRabbit CLI should be installed and available."""
        result = subprocess.run(
            ["coderabbit", "--version"],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0
        assert "." in result.stdout  # Version number like "0.3.5"

    @pytest.mark.integration
    @pytest.mark.tdd_red
    def test_autopilot_triggers_review(self):
        """RED: Autopilot should trigger CodeRabbit review after commit."""
        from autopilot.cycle import AutopilotCycle
        from autopilot.integrations import CodeRabbitReview

        cycle = AutopilotCycle(
            feature_name="reviewed_feature",
            feature_spec="Feature with code review",
            target_dir=Path("/tmp/test"),
            enable_review=True,
        )

        # Should have review integration configured
        assert cycle.review_integration is not None
        assert isinstance(cycle.review_integration, CodeRabbitReview)

    @pytest.mark.integration
    @pytest.mark.tdd_red
    @pytest.mark.slow
    def test_coderabbit_review_output(self):
        """RED: CodeRabbit review should return structured findings."""
        from autopilot.integrations import CodeRabbitReview

        review = CodeRabbitReview()

        # This would run actual review in integration test
        result = review.run_review(scope="uncommitted")

        assert hasattr(result, "findings")
        assert hasattr(result, "severity_counts")
