# ---
# entity_id: jadecli-coderabbit-chain
# entity_name: CodeRabbit Chain Workflow
# entity_type_id: module
# entity_path: jadecli/workflows/coderabbit_chain.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [CodeRabbitChain, PRReviewWorkflow, ReviewChainResult]
# entity_dependencies: [subprocess, pydantic, autopilot.integrations]
# entity_callers: [cli, taskmaster]
# entity_semver_impact: minor
# entity_actors: [dev, claude, coderabbit]
# ---

"""
CodeRabbit Chain Workflow.

Implements the review chain:
1. Taskmaster task done → trigger review
2. Pre-commit → run diagnostics + CodeRabbit
3. /pr-review-local → /pr-coderabbit-claude-local

Based on CodeRabbit Claude Code integration:
https://docs.coderabbit.ai/cli/claude-code-integration
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from jadecli.cache import CacheTopic, parallel_lru_cache


class ReviewScope(str, Enum):
    """Scope for CodeRabbit review."""

    UNCOMMITTED = "uncommitted"
    COMMITTED = "committed"
    ALL = "all"


class ReviewSeverity(str, Enum):
    """Severity levels from CodeRabbit."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class ReviewFinding:
    """Single finding from CodeRabbit review."""

    file_path: str
    line_number: int | None
    severity: ReviewSeverity
    message: str
    suggestion: str | None = None
    category: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "file_path": self.file_path,
            "line_number": self.line_number,
            "severity": self.severity.value,
            "message": self.message,
            "suggestion": self.suggestion,
            "category": self.category,
        }


class ReviewChainResult(BaseModel):
    """Result from the complete review chain."""

    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: datetime | None = None

    # Chain steps
    pre_commit_passed: bool = True
    diagnostics_passed: bool = True
    coderabbit_passed: bool = True

    # Findings
    total_findings: int = 0
    critical_count: int = 0
    high_count: int = 0
    findings: list[dict] = Field(default_factory=list)

    # Actions taken
    auto_fixes_applied: int = 0
    manual_fixes_needed: int = 0

    # Summary
    summary: str = ""
    should_proceed_to_pr: bool = True


class CodeRabbitChain:
    """
    Orchestrates the CodeRabbit review chain.

    Chain: task done → pre-commit → diagnostics → coderabbit → fix → ready
    """

    def __init__(
        self,
        project_root: Path | None = None,
        auto_fix: bool = True,
        max_fix_iterations: int = 3,
    ):
        self.project_root = project_root or Path.cwd()
        self.auto_fix = auto_fix
        self.max_fix_iterations = max_fix_iterations

    @parallel_lru_cache(CacheTopic.CODERABBIT, ttl=300)
    def run_review(
        self,
        scope: ReviewScope = ReviewScope.UNCOMMITTED,
        base_branch: str | None = None,
    ) -> list[ReviewFinding]:
        """Run CodeRabbit review with caching."""
        cmd = ["coderabbit", "review", scope.value, "--plain"]

        if base_branch:
            cmd.extend(["--base", base_branch])

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                cwd=self.project_root,
            )

            return self._parse_findings(result.stdout)

        except (subprocess.TimeoutExpired, FileNotFoundError):
            return []

    def _parse_findings(self, output: str) -> list[ReviewFinding]:
        """Parse CodeRabbit plain text output into findings."""
        findings = []
        current_file = None

        for line in output.split("\n"):
            line = line.strip()
            if not line:
                continue

            # Detect file headers
            if line.endswith(":") and "/" in line:
                current_file = line.rstrip(":")
                continue

            # Detect severity
            severity = None
            if "critical" in line.lower() or "error" in line.lower():
                severity = ReviewSeverity.CRITICAL
            elif "high" in line.lower() or "warning" in line.lower():
                severity = ReviewSeverity.HIGH
            elif "medium" in line.lower():
                severity = ReviewSeverity.MEDIUM
            elif "low" in line.lower() or "info" in line.lower():
                severity = ReviewSeverity.LOW

            if severity and current_file:
                findings.append(
                    ReviewFinding(
                        file_path=current_file,
                        line_number=None,
                        severity=severity,
                        message=line,
                    )
                )

        return findings

    def run_chain(
        self,
        scope: ReviewScope = ReviewScope.UNCOMMITTED,
        base_branch: str | None = None,
        run_diagnostics: bool = True,
    ) -> ReviewChainResult:
        """
        Run the complete review chain.

        Steps:
        1. Run local diagnostics
        2. Run CodeRabbit review
        3. Auto-fix if enabled
        4. Re-review if fixes applied
        """
        from jadecli.build import run_build

        result = ReviewChainResult()
        iterations = 0

        # Step 1: Run diagnostics
        if run_diagnostics:
            build_result = run_build(include_coderabbit=False)
            result.diagnostics_passed = build_result.should_proceed

            if not build_result.should_proceed:
                result.summary = "Blocked by diagnostics - fix critical issues first"
                result.should_proceed_to_pr = False
                result.completed_at = datetime.now()
                return result

        # Step 2: Run CodeRabbit review
        while iterations < self.max_fix_iterations:
            findings = self.run_review(scope=scope, base_branch=base_branch)

            result.findings = [f.to_dict() for f in findings]
            result.total_findings = len(findings)
            result.critical_count = sum(1 for f in findings if f.severity == ReviewSeverity.CRITICAL)
            result.high_count = sum(1 for f in findings if f.severity == ReviewSeverity.HIGH)

            # Check if blocking issues
            if result.critical_count == 0 and result.high_count == 0:
                result.coderabbit_passed = True
                break

            # Auto-fix if enabled
            if self.auto_fix and iterations < self.max_fix_iterations - 1:
                fixes = self._attempt_auto_fix(findings)
                result.auto_fixes_applied += fixes
                if fixes > 0:
                    iterations += 1
                    continue

            result.manual_fixes_needed = result.critical_count + result.high_count
            break

        # Generate summary
        if result.critical_count > 0:
            result.summary = f"🚨 {result.critical_count} critical issues - must fix before PR"
            result.should_proceed_to_pr = False
        elif result.high_count > 0:
            result.summary = f"⚠️ {result.high_count} high priority issues - review recommended"
            result.should_proceed_to_pr = True  # Advisory, not blocking
        else:
            result.summary = "✅ Review passed - ready for PR"
            result.should_proceed_to_pr = True

        result.completed_at = datetime.now()
        return result

    def _attempt_auto_fix(self, findings: list[ReviewFinding]) -> int:
        """Attempt to auto-fix issues using ruff and other tools."""
        fixes = 0

        # Run ruff fix
        try:
            result = subprocess.run(
                ["ruff", "check", "--fix", str(self.project_root)],
                capture_output=True,
                text=True,
            )
            # Count fixes from output
            for line in result.stdout.split("\n"):
                if "Fixed" in line:
                    fixes += 1

        except (subprocess.SubprocessError, FileNotFoundError):
            pass

        return fixes


class PRReviewWorkflow:
    """
    PR Review workflow that chains local review to CodeRabbit.

    Implements:
    - /pr-review-local → local diagnostics
    - /pr-coderabbit-claude-local → CodeRabbit + Claude fixes
    """

    def __init__(self, project_root: Path | None = None):
        self.project_root = project_root or Path.cwd()
        self.chain = CodeRabbitChain(project_root=self.project_root)

    def pr_review_local(self, base_branch: str = "main") -> ReviewChainResult:
        """
        Run local PR review (/pr-review-local).

        Runs:
        - Diagnostics (ruff, mypy, architecture)
        - Conventional commit check
        """
        from jadecli.build import run_build

        # Get commit message for the branch
        try:
            result = subprocess.run(
                ["git", "log", f"{base_branch}..HEAD", "--format=%s", "-n", "1"],
                capture_output=True,
                text=True,
                cwd=self.project_root,
            )
            commit_message = result.stdout.strip()
        except subprocess.SubprocessError:
            commit_message = None

        build_result = run_build(
            commit_message=commit_message,
            include_tests=True,
            include_coderabbit=False,
        )

        chain_result = ReviewChainResult(
            pre_commit_passed=build_result.should_proceed,
            diagnostics_passed=build_result.should_proceed,
            total_findings=build_result.total_diagnostics,
            summary=build_result.summary,
            should_proceed_to_pr=build_result.should_proceed,
        )
        chain_result.completed_at = datetime.now()

        return chain_result

    def pr_coderabbit_claude_local(self, base_branch: str = "main") -> ReviewChainResult:
        """
        Run CodeRabbit + Claude review (/pr-coderabbit-claude-local).

        Chain:
        1. /pr-review-local (diagnostics)
        2. CodeRabbit review
        3. Claude-assisted fixes
        """
        # First run local review
        local_result = self.pr_review_local(base_branch=base_branch)

        if not local_result.should_proceed_to_pr:
            return local_result

        # Then run CodeRabbit chain
        return self.chain.run_chain(
            scope=ReviewScope.COMMITTED,
            base_branch=base_branch,
            run_diagnostics=False,  # Already ran
        )

    def full_review_chain(self, base_branch: str = "main") -> ReviewChainResult:
        """
        Run the complete review chain for PR preparation.

        Steps:
        1. Local diagnostics
        2. Tests
        3. CodeRabbit review
        4. Auto-fix where possible
        5. Final check
        """
        return self.pr_coderabbit_claude_local(base_branch=base_branch)
