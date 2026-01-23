# ---
# entity_id: autopilot-integrations
# entity_name: Autopilot Integrations
# entity_type_id: module
# entity_path: autopilot/integrations.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T20:00:00Z
# entity_exports: [CodeRabbitReview, ReviewResult, ReviewFinding]
# entity_dependencies: [subprocess, pydantic]
# entity_callers: [cycle]
# entity_callees: []
# entity_semver_impact: minor
# entity_actors: [dev, claude, coderabbit]
# ---

"""
Autopilot integrations with external tools.

Currently supports:
- CodeRabbit CLI: Automated code review
"""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Severity(str, Enum):
    """Review finding severity levels."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class ReviewFinding:
    """Single finding from code review."""

    file: str
    line: int | None
    severity: Severity
    message: str
    suggestion: str | None = None
    category: str | None = None


@dataclass
class ReviewResult:
    """Result from code review."""

    success: bool
    findings: list[ReviewFinding] = field(default_factory=list)
    severity_counts: dict[str, int] = field(default_factory=dict)
    raw_output: str = ""
    error: str | None = None

    @property
    def has_critical(self) -> bool:
        """Check if any critical issues found."""
        return self.severity_counts.get("critical", 0) > 0

    @property
    def has_blocking(self) -> bool:
        """Check if any blocking issues (critical or high)."""
        return (
            self.severity_counts.get("critical", 0) > 0
            or self.severity_counts.get("high", 0) > 0
        )


class CodeRabbitReview:
    """CodeRabbit CLI integration for code review."""

    def __init__(self, cli_path: str = "coderabbit"):
        self.cli_path = cli_path
        self._verify_installation()

    def _verify_installation(self) -> None:
        """Verify CodeRabbit CLI is installed."""
        try:
            result = subprocess.run(
                [self.cli_path, "--version"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.version = result.stdout.strip()
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            raise RuntimeError(
                "CodeRabbit CLI not found. Install with: "
                "curl -fsSL https://cli.coderabbit.ai/install.sh | sh"
            ) from e

    def run_review(
        self,
        scope: str = "uncommitted",
        base_branch: str | None = None,
        plain: bool = True,
    ) -> ReviewResult:
        """
        Run CodeRabbit code review.

        Args:
            scope: "uncommitted", "committed", or "all"
            base_branch: Branch to compare against (e.g., "main")
            plain: Use plain text output (vs JSON)

        Returns:
            ReviewResult with findings
        """
        cmd = [self.cli_path, "review"]

        if scope == "uncommitted":
            cmd.append("uncommitted")
        elif scope == "committed":
            cmd.append("committed")

        if base_branch:
            cmd.extend(["--base", base_branch])

        if plain:
            cmd.append("--plain")

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # 5 minute timeout
            )

            return self._parse_output(result.stdout, result.returncode == 0)

        except subprocess.TimeoutExpired:
            return ReviewResult(
                success=False,
                error="Review timed out after 5 minutes",
            )
        except Exception as e:
            return ReviewResult(
                success=False,
                error=str(e),
            )

    def _parse_output(self, output: str, success: bool) -> ReviewResult:
        """Parse CodeRabbit output into structured result."""
        findings = []
        severity_counts = {s.value: 0 for s in Severity}

        # Parse plain text output
        # Format varies, this is a simplified parser
        current_file = None
        for line in output.split("\n"):
            line = line.strip()

            # Detect file headers
            if line.endswith(":") and "/" in line:
                current_file = line.rstrip(":")
                continue

            # Detect severity markers
            severity = None
            if "critical" in line.lower() or "error" in line.lower():
                severity = Severity.CRITICAL
            elif "high" in line.lower() or "warning" in line.lower():
                severity = Severity.HIGH
            elif "medium" in line.lower():
                severity = Severity.MEDIUM
            elif "low" in line.lower() or "info" in line.lower():
                severity = Severity.LOW

            if severity and current_file:
                findings.append(
                    ReviewFinding(
                        file=current_file,
                        line=None,
                        severity=severity,
                        message=line,
                    )
                )
                severity_counts[severity.value] += 1

        return ReviewResult(
            success=success,
            findings=findings,
            severity_counts=severity_counts,
            raw_output=output,
        )

    def get_review_summary(self, result: ReviewResult) -> str:
        """Generate human-readable summary of review."""
        if not result.success:
            return f"Review failed: {result.error or 'Unknown error'}"

        total = len(result.findings)
        if total == 0:
            return "No issues found."

        lines = [
            f"Found {total} issue(s):",
            f"  Critical: {result.severity_counts.get('critical', 0)}",
            f"  High: {result.severity_counts.get('high', 0)}",
            f"  Medium: {result.severity_counts.get('medium', 0)}",
            f"  Low: {result.severity_counts.get('low', 0)}",
        ]

        if result.has_blocking:
            lines.append("\n⚠️  Blocking issues found - review required before merge")

        return "\n".join(lines)
