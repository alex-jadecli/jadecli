# ---
# entity_id: autopilot-cycle
# entity_name: Autopilot Cycle
# entity_type_id: module
# entity_path: autopilot/cycle.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T20:00:00Z
# entity_exports: [AutopilotCycle, RedPhase, GreenPhase, CommitPhase, CycleResult, TestResult, ImplResult]
# entity_dependencies: [pydantic, pathlib, subprocess]
# entity_callers: [cli, claude, tests]
# entity_callees: [lean_mode, integrations]
# entity_semver_impact: minor
# entity_breaking_change_risk: medium
# entity_actors: [dev, claude, coderabbit]
# entity_diagram: diagrams/autopilot/tdd_cycle.md
# ---

"""
Autopilot TDD Cycle - RED-GREEN-COMMIT automation.

This module implements autonomous test-driven development:
1. RED: Generate failing test from feature spec
2. GREEN: Implement minimum code to pass test
3. COMMIT: Create conventional commit
4. (Optional) REVIEW: Trigger CodeRabbit review
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING

from pydantic import BaseModel, Field

if TYPE_CHECKING:
    from autopilot.integrations import CodeRabbitReview
    from autopilot.lean_mode import MCPMode


class Phase(str, Enum):
    """TDD cycle phases."""

    RED = "red"
    GREEN = "green"
    COMMIT = "commit"
    REVIEW = "review"


@dataclass
class TestResult:
    """Result from RED phase test generation."""

    test_file_path: str
    test_content: str
    expected_error: str | None = None
    frontmatter: dict = field(default_factory=dict)


@dataclass
class ImplResult:
    """Result from GREEN phase implementation."""

    impl_file_path: str
    impl_content: str
    frontmatter: dict = field(default_factory=dict)


@dataclass
class CommitResult:
    """Result from COMMIT phase."""

    commit_message: str
    commit_hash: str | None = None
    files_committed: list[str] = field(default_factory=list)


class CycleResult(BaseModel):
    """Result from complete autopilot cycle."""

    feature_name: str
    completed: bool = False
    tests_passing: bool = False
    iterations: int = 0
    commits: list[str] = Field(default_factory=list)
    review_findings: list[dict] = Field(default_factory=list)
    duration_seconds: float = 0.0
    error: str | None = None


class RedPhase:
    """RED phase - generate failing test."""

    def __init__(
        self,
        feature_name: str,
        test_description: str,
        target_dir: Path | None = None,
    ):
        self.feature_name = feature_name
        self.test_description = test_description
        self.target_dir = target_dir or Path.cwd()

    def generate_test(self) -> TestResult:
        """Generate a failing test for the feature."""
        test_file = f"tests/test_{self.feature_name}.py"

        # Generate frontmatter
        frontmatter = self._generate_frontmatter()

        # Generate test content
        test_content = self._generate_test_content(frontmatter)

        return TestResult(
            test_file_path=test_file,
            test_content=test_content,
            expected_error="ImportError",
            frontmatter=frontmatter,
        )

    def _generate_frontmatter(self) -> dict:
        """Generate entity frontmatter for test file."""
        return {
            "entity_id": f"test-{self.feature_name}",
            "entity_name": f"{self.feature_name.replace('_', ' ').title()} Tests",
            "entity_type_id": "module",
            "entity_path": f"tests/test_{self.feature_name}.py",
            "entity_language": "python",
            "entity_state": "active",
            "entity_created": datetime.now().astimezone().isoformat(),
            "entity_tdd_cycle": "red-green-refactor",
            "entity_test_coverage": f"{self.feature_name}",
        }

    def _generate_test_content(self, frontmatter: dict) -> str:
        """Generate test file content."""
        fm_lines = ["# ---"]
        for key, value in frontmatter.items():
            fm_lines.append(f"# {key}: {value}")
        fm_lines.append("# ---")
        fm_str = "\n".join(fm_lines)

        return f'''{fm_str}

"""
TDD Tests for {self.feature_name}.

{self.test_description}
"""

import pytest
from {self.feature_name} import {self._get_main_function()}


class Test{self._get_class_name()}:
    """Tests for {self.feature_name}."""

    @pytest.mark.unit
    @pytest.mark.tdd_red
    def test_{self.feature_name}_basic(self):
        """RED: {self.test_description}"""
        # TODO: Implement test based on spec
        result = {self._get_main_function()}()
        assert result is not None
'''

    def _get_class_name(self) -> str:
        """Convert feature name to class name."""
        return "".join(word.title() for word in self.feature_name.split("_"))

    def _get_main_function(self) -> str:
        """Get main function name from feature."""
        return self.feature_name


class GreenPhase:
    """GREEN phase - implement minimum code to pass tests."""

    def __init__(
        self,
        feature_name: str,
        test_file_path: str,
        failing_test_output: str,
        target_dir: Path | None = None,
    ):
        self.feature_name = feature_name
        self.test_file_path = test_file_path
        self.failing_test_output = failing_test_output
        self.target_dir = target_dir or Path.cwd()

    def generate_implementation(self) -> ImplResult:
        """Generate minimum implementation to pass tests."""
        impl_file = f"{self.feature_name}.py"

        frontmatter = self._generate_frontmatter()
        impl_content = self._generate_impl_content(frontmatter)

        return ImplResult(
            impl_file_path=impl_file,
            impl_content=impl_content,
            frontmatter=frontmatter,
        )

    def _generate_frontmatter(self) -> dict:
        """Generate entity frontmatter for implementation."""
        return {
            "entity_id": f"module-{self.feature_name}",
            "entity_name": self.feature_name.replace("_", " ").title(),
            "entity_type_id": "module",
            "entity_path": f"{self.feature_name}.py",
            "entity_language": "python",
            "entity_state": "active",
            "entity_created": datetime.now().astimezone().isoformat(),
            "entity_callers": [f"test-{self.feature_name}"],
        }

    def _generate_impl_content(self, frontmatter: dict) -> str:
        """Generate minimal implementation."""
        fm_lines = ["# ---"]
        for key, value in frontmatter.items():
            if isinstance(value, list):
                fm_lines.append(f"# {key}: {value}")
            else:
                fm_lines.append(f"# {key}: {value}")
        fm_lines.append("# ---")
        fm_str = "\n".join(fm_lines)

        return f'''{fm_str}

"""
{self.feature_name.replace('_', ' ').title()} implementation.

Minimum implementation to pass tests.
"""


def {self.feature_name}():
    """Main function for {self.feature_name}."""
    # Minimum implementation to pass tests
    return True
'''


class CommitPhase:
    """COMMIT phase - create conventional commit."""

    def __init__(
        self,
        feature_name: str,
        phase_completed: str,
        files_changed: list[str],
    ):
        self.feature_name = feature_name
        self.phase_completed = phase_completed
        self.files_changed = files_changed

    def generate_commit_message(self) -> str:
        """Generate conventional commit message."""
        prefix = self._get_commit_prefix()
        scope = self.feature_name.replace("_", "-")

        if self.phase_completed == "red":
            description = f"add failing tests for {self.feature_name}"
        elif self.phase_completed == "green":
            description = f"implement {self.feature_name} to pass tests"
        else:
            description = f"refactor {self.feature_name}"

        message = f"{prefix}({scope}): {description}"

        # Add body with files
        body = "\n\nFiles changed:\n"
        for f in self.files_changed:
            body += f"- {f}\n"

        # Add co-author
        body += "\nCo-Authored-By: Claude Opus 4.5 <noreply@anthropic.com>"

        return message + body

    def _get_commit_prefix(self) -> str:
        """Get conventional commit prefix based on phase."""
        if self.phase_completed == "red":
            return "test"
        elif self.phase_completed == "green":
            return "feat"
        else:
            return "refactor"

    def execute_commit(self, message: str) -> CommitResult:
        """Execute git commit."""
        # Stage files
        for f in self.files_changed:
            subprocess.run(["git", "add", f], check=True)

        # Commit
        result = subprocess.run(
            ["git", "commit", "-m", message],
            capture_output=True,
            text=True,
        )

        commit_hash = None
        if result.returncode == 0:
            # Get commit hash
            hash_result = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                capture_output=True,
                text=True,
            )
            commit_hash = hash_result.stdout.strip()[:7]

        return CommitResult(
            commit_message=message,
            commit_hash=commit_hash,
            files_committed=self.files_changed,
        )


class AutopilotCycle:
    """Complete autopilot TDD cycle."""

    def __init__(
        self,
        feature_name: str,
        feature_spec: str,
        target_dir: Path | None = None,
        max_iterations: int = 5,
        enable_review: bool = False,
        mcp_mode: MCPMode | None = None,
    ):
        self.feature_name = feature_name
        self.feature_spec = feature_spec
        self.target_dir = target_dir or Path.cwd()
        self.max_iterations = max_iterations
        self.enable_review = enable_review

        # Import here to avoid circular import
        from autopilot.lean_mode import MCPMode

        self.mcp_mode = mcp_mode or MCPMode.LEAN

        self.current_phase = "red"
        self.iterations = 0

        # Initialize review integration if enabled
        self.review_integration: CodeRabbitReview | None = None
        if enable_review:
            from autopilot.integrations import CodeRabbitReview

            self.review_integration = CodeRabbitReview()

    def advance_phase(self) -> None:
        """Advance to next phase in cycle."""
        phases = ["red", "green", "commit"]
        current_idx = phases.index(self.current_phase)
        next_idx = (current_idx + 1) % len(phases)

        if next_idx == 0:
            self.iterations += 1

        self.current_phase = phases[next_idx]

    async def run(self) -> CycleResult:
        """Run complete TDD cycle."""
        import time

        start_time = time.time()
        commits = []

        try:
            while self.iterations < self.max_iterations:
                if self.current_phase == "red":
                    await self._run_red_phase()
                elif self.current_phase == "green":
                    await self._run_green_phase()
                elif self.current_phase == "commit":
                    commit = await self._run_commit_phase()
                    if commit:
                        commits.append(commit)

                    # Check if tests pass
                    if await self._tests_pass():
                        return CycleResult(
                            feature_name=self.feature_name,
                            completed=True,
                            tests_passing=True,
                            iterations=self.iterations + 1,
                            commits=commits,
                            duration_seconds=time.time() - start_time,
                        )

                self.advance_phase()

            return CycleResult(
                feature_name=self.feature_name,
                completed=False,
                tests_passing=False,
                iterations=self.iterations,
                commits=commits,
                duration_seconds=time.time() - start_time,
                error="Max iterations reached",
            )

        except Exception as e:
            return CycleResult(
                feature_name=self.feature_name,
                completed=False,
                tests_passing=False,
                iterations=self.iterations,
                commits=commits,
                duration_seconds=time.time() - start_time,
                error=str(e),
            )

    async def _run_red_phase(self) -> TestResult:
        """Execute RED phase."""
        red = RedPhase(
            feature_name=self.feature_name,
            test_description=self.feature_spec,
            target_dir=self.target_dir,
        )
        return red.generate_test()

    async def _run_green_phase(self) -> ImplResult:
        """Execute GREEN phase."""
        green = GreenPhase(
            feature_name=self.feature_name,
            test_file_path=f"tests/test_{self.feature_name}.py",
            failing_test_output="",
            target_dir=self.target_dir,
        )
        return green.generate_implementation()

    async def _run_commit_phase(self) -> str | None:
        """Execute COMMIT phase."""
        commit = CommitPhase(
            feature_name=self.feature_name,
            phase_completed="green",
            files_changed=[
                f"tests/test_{self.feature_name}.py",
                f"{self.feature_name}.py",
            ],
        )
        message = commit.generate_commit_message()
        return message

    async def _tests_pass(self) -> bool:
        """Check if all tests pass."""
        result = subprocess.run(
            ["pytest", f"tests/test_{self.feature_name}.py", "-v"],
            capture_output=True,
        )
        return result.returncode == 0
