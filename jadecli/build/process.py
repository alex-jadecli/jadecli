# ---
# entity_id: jadecli-build-process
# entity_name: Build Process Orchestrator
# entity_type_id: module
# entity_path: jadecli/build/process.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [BuildProcess, BuildPhase, BuildResult, run_build]
# entity_dependencies: [pydantic, subprocess]
# entity_callers: [cli, pre-commit]
# entity_semver_impact: minor
# entity_actors: [dev, claude]
# ---

"""
Build Process Orchestrator for JadeCLI.

Modern build process that:
- Runs diagnostics without aggressive blocking
- Groups issues by priority for focused review
- Integrates with conventional commits and semver
- Prepares foundation for jade-ide and jade-cli
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Callable

from pydantic import BaseModel, Field

from jadecli.build.diagnostics import DiagnosticReport, collect_diagnostics


class BuildPhase(str, Enum):
    """Phases of the build process."""

    LINT = "lint"
    TYPE_CHECK = "type_check"
    ARCHITECTURE = "architecture"
    TEST = "test"
    CODERABBIT = "coderabbit"
    CONVENTIONAL_COMMIT = "conventional_commit"
    SEMVER = "semver"


@dataclass
class PhaseResult:
    """Result from a single build phase."""

    phase: BuildPhase
    success: bool
    duration_seconds: float = 0.0
    diagnostics: DiagnosticReport | None = None
    output: str = ""
    error: str | None = None


class BuildResult(BaseModel):
    """Complete build result with all phases."""

    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: datetime | None = None
    success: bool = True
    phases: list[dict] = Field(default_factory=list)
    total_diagnostics: int = 0
    blocking_issues: int = 0
    summary: str = ""
    should_proceed: bool = True


class BuildProcess:
    """
    Orchestrates the build process with priority-based diagnostics.

    Non-blocking by default:
    - Only CRITICAL issues block (security, secrets)
    - HIGH issues warn prominently but don't block
    - MEDIUM/LOW issues are informational

    Integrates with:
    - Pre-commit hooks
    - Taskmaster task completion
    - CodeRabbit review workflow
    - Conventional commits
    - Semver releases
    """

    def __init__(
        self,
        project_root: Path | None = None,
        phases: list[BuildPhase] | None = None,
        block_on_high: bool = False,
    ):
        self.project_root = project_root or Path.cwd()
        self.phases = phases or [
            BuildPhase.LINT,
            BuildPhase.TYPE_CHECK,
            BuildPhase.ARCHITECTURE,
        ]
        self.block_on_high = block_on_high
        self.results: list[PhaseResult] = []

    def run(self, files: list[Path] | None = None, commit_message: str | None = None) -> BuildResult:
        """Run all configured build phases."""
        import time

        start_time = datetime.now()
        total_diagnostics = 0
        blocking = 0
        all_success = True

        for phase in self.phases:
            phase_start = time.perf_counter()

            try:
                result = self._run_phase(phase, files, commit_message)
                result.duration_seconds = time.perf_counter() - phase_start
                self.results.append(result)

                if result.diagnostics:
                    total_diagnostics += result.diagnostics.total_diagnostics
                    blocking += result.diagnostics.blocking_count

                if not result.success:
                    all_success = False

            except Exception as e:
                self.results.append(
                    PhaseResult(
                        phase=phase,
                        success=False,
                        error=str(e),
                        duration_seconds=time.perf_counter() - phase_start,
                    )
                )
                all_success = False

        # Determine if we should proceed
        should_proceed = blocking == 0
        if self.block_on_high:
            high_count = sum(
                r.diagnostics.high_count for r in self.results if r.diagnostics
            )
            should_proceed = should_proceed and high_count == 0

        # Generate summary
        phase_summaries = []
        for result in self.results:
            status = "✅" if result.success else "❌"
            phase_summaries.append(f"{status} {result.phase.value}")

        summary = " | ".join(phase_summaries)
        if blocking > 0:
            summary += f"\n🚨 {blocking} blocking issue(s) - must fix before commit"

        return BuildResult(
            started_at=start_time,
            completed_at=datetime.now(),
            success=all_success,
            phases=[
                {
                    "phase": r.phase.value,
                    "success": r.success,
                    "duration_seconds": r.duration_seconds,
                    "diagnostics": r.diagnostics.model_dump() if r.diagnostics else None,
                    "error": r.error,
                }
                for r in self.results
            ],
            total_diagnostics=total_diagnostics,
            blocking_issues=blocking,
            summary=summary,
            should_proceed=should_proceed,
        )

    def _run_phase(
        self,
        phase: BuildPhase,
        files: list[Path] | None,
        commit_message: str | None,
    ) -> PhaseResult:
        """Run a single build phase."""
        if phase == BuildPhase.LINT:
            diagnostics = collect_diagnostics(
                files=files,
                include_ruff=True,
                include_mypy=False,
                include_architecture=False,
            )
            return PhaseResult(
                phase=phase,
                success=not diagnostics.should_block,
                diagnostics=diagnostics,
            )

        elif phase == BuildPhase.TYPE_CHECK:
            diagnostics = collect_diagnostics(
                files=files,
                include_ruff=False,
                include_mypy=True,
                include_architecture=False,
            )
            return PhaseResult(
                phase=phase,
                success=not diagnostics.should_block,
                diagnostics=diagnostics,
            )

        elif phase == BuildPhase.ARCHITECTURE:
            diagnostics = collect_diagnostics(
                files=files,
                include_ruff=False,
                include_mypy=False,
                include_architecture=True,
            )
            return PhaseResult(
                phase=phase,
                success=not diagnostics.should_block,
                diagnostics=diagnostics,
            )

        elif phase == BuildPhase.CONVENTIONAL_COMMIT:
            if not commit_message:
                return PhaseResult(phase=phase, success=True)

            diagnostics = collect_diagnostics(
                files=[],
                commit_message=commit_message,
                include_ruff=False,
                include_mypy=False,
                include_architecture=False,
            )
            return PhaseResult(
                phase=phase,
                success=diagnostics.high_count == 0,
                diagnostics=diagnostics,
            )

        elif phase == BuildPhase.TEST:
            return self._run_tests(files)

        elif phase == BuildPhase.CODERABBIT:
            return self._run_coderabbit()

        else:
            return PhaseResult(phase=phase, success=True)

    def _run_tests(self, files: list[Path] | None) -> PhaseResult:
        """Run pytest tests."""
        try:
            cmd = ["pytest", "-v", "--tb=short"]
            if files:
                # Find related test files
                test_files = []
                for f in files:
                    test_file = Path("tests") / f"test_{f.stem}.py"
                    if test_file.exists():
                        test_files.append(str(test_file))
                if test_files:
                    cmd.extend(test_files)

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

            return PhaseResult(
                phase=BuildPhase.TEST,
                success=result.returncode == 0,
                output=result.stdout,
                error=result.stderr if result.returncode != 0 else None,
            )

        except subprocess.TimeoutExpired:
            return PhaseResult(
                phase=BuildPhase.TEST,
                success=False,
                error="Tests timed out after 5 minutes",
            )
        except FileNotFoundError:
            return PhaseResult(
                phase=BuildPhase.TEST,
                success=True,
                output="pytest not found - skipping tests",
            )

    def _run_coderabbit(self) -> PhaseResult:
        """Run CodeRabbit review."""
        try:
            result = subprocess.run(
                ["coderabbit", "review", "uncommitted", "--plain"],
                capture_output=True,
                text=True,
                timeout=300,
            )

            return PhaseResult(
                phase=BuildPhase.CODERABBIT,
                success=True,  # CodeRabbit findings are advisory
                output=result.stdout,
            )

        except subprocess.TimeoutExpired:
            return PhaseResult(
                phase=BuildPhase.CODERABBIT,
                success=True,
                error="CodeRabbit review timed out",
            )
        except FileNotFoundError:
            return PhaseResult(
                phase=BuildPhase.CODERABBIT,
                success=True,
                output="CodeRabbit CLI not found - skipping review",
            )


def run_build(
    files: list[Path] | None = None,
    commit_message: str | None = None,
    include_tests: bool = False,
    include_coderabbit: bool = False,
    block_on_high: bool = False,
) -> BuildResult:
    """
    Convenience function to run build process.

    Args:
        files: Files to check (defaults to staged files)
        commit_message: Commit message to validate
        include_tests: Run tests
        include_coderabbit: Run CodeRabbit review
        block_on_high: Block on HIGH priority issues (not just CRITICAL)

    Returns:
        BuildResult with all phase results
    """
    phases = [
        BuildPhase.LINT,
        BuildPhase.TYPE_CHECK,
        BuildPhase.ARCHITECTURE,
    ]

    if commit_message:
        phases.append(BuildPhase.CONVENTIONAL_COMMIT)

    if include_tests:
        phases.append(BuildPhase.TEST)

    if include_coderabbit:
        phases.append(BuildPhase.CODERABBIT)

    process = BuildProcess(phases=phases, block_on_high=block_on_high)
    return process.run(files=files, commit_message=commit_message)
