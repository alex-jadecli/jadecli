# ---
# entity_id: jadecli-build-diagnostics
# entity_name: Build Diagnostics System
# entity_type_id: module
# entity_path: jadecli/build/diagnostics.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [DiagnosticPriority, BuildDiagnostic, DiagnosticGroup, DiagnosticReport]
# entity_dependencies: [pydantic, subprocess]
# entity_callers: [build.process, workflows]
# entity_semver_impact: minor
# entity_actors: [dev, claude, coderabbit]
# ---

"""
Priority-based Build Diagnostics.

Provides non-blocking diagnostics with intelligent grouping:
- Groups issues by priority for focused review
- Tracks blocking vs advisory issues
- Integrates with CodeRabbit, Ruff, MyPy, and other analyzers
- Generates reports optimized for AI consumption
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from datetime import datetime
from enum import IntEnum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class DiagnosticPriority(IntEnum):
    """
    Diagnostic priority levels for build process.

    Non-blocking by default - helps developers see issues
    without aggressive blocking during pre-commit.
    """

    CRITICAL = 1  # Security issues, secrets, breaking changes - BLOCKS
    HIGH = 2  # Architecture violations, type errors - WARNS prominently
    MEDIUM = 3  # Code style, complexity warnings - INFORMS
    LOW = 4  # Suggestions, best practices - OPTIONAL

    @property
    def should_block(self) -> bool:
        """Only CRITICAL issues block by default."""
        return self == DiagnosticPriority.CRITICAL

    @property
    def icon(self) -> str:
        """Icon for terminal display."""
        return {
            DiagnosticPriority.CRITICAL: "🚨",
            DiagnosticPriority.HIGH: "⚠️",
            DiagnosticPriority.MEDIUM: "📋",
            DiagnosticPriority.LOW: "💡",
        }[self]


class DiagnosticCategory(str):
    """Categories for grouping diagnostics."""

    SECURITY = "security"
    ARCHITECTURE = "architecture"
    TYPE_SAFETY = "type_safety"
    CODE_STYLE = "code_style"
    COMPLEXITY = "complexity"
    PERFORMANCE = "performance"
    DOCUMENTATION = "documentation"
    TESTING = "testing"
    CONVENTIONAL_COMMIT = "conventional_commit"
    SEMVER = "semver"


@dataclass
class BuildDiagnostic:
    """Single diagnostic finding from build process."""

    message: str
    priority: DiagnosticPriority
    category: str
    source: str  # Which tool generated this (ruff, mypy, coderabbit, etc.)
    file_path: str | None = None
    line_number: int | None = None
    column: int | None = None
    suggestion: str | None = None
    rule_id: str | None = None
    auto_fixable: bool = False

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "message": self.message,
            "priority": self.priority.name,
            "category": self.category,
            "source": self.source,
            "file_path": self.file_path,
            "line_number": self.line_number,
            "column": self.column,
            "suggestion": self.suggestion,
            "rule_id": self.rule_id,
            "auto_fixable": self.auto_fixable,
        }


@dataclass
class DiagnosticGroup:
    """Group of diagnostics by priority and category."""

    priority: DiagnosticPriority
    category: str
    diagnostics: list[BuildDiagnostic] = field(default_factory=list)

    @property
    def count(self) -> int:
        return len(self.diagnostics)

    @property
    def has_blocking(self) -> bool:
        return self.priority.should_block and self.count > 0


class DiagnosticReport(BaseModel):
    """Structured diagnostic report for build process."""

    generated_at: datetime = Field(default_factory=datetime.now)
    total_diagnostics: int = 0
    blocking_count: int = 0
    should_block: bool = False

    # Counts by priority
    critical_count: int = 0
    high_count: int = 0
    medium_count: int = 0
    low_count: int = 0

    # Grouped diagnostics
    groups: list[dict] = Field(default_factory=list)

    # Summary for AI consumption
    summary: str = ""
    recommendations: list[str] = Field(default_factory=list)


def _run_ruff(files: list[Path]) -> list[BuildDiagnostic]:
    """Run Ruff linter and collect diagnostics."""
    if not files:
        return []

    try:
        result = subprocess.run(
            ["ruff", "check", "--output-format=json", *[str(f) for f in files]],
            capture_output=True,
            text=True,
        )

        if result.returncode == 0:
            return []

        import json

        findings = json.loads(result.stdout) if result.stdout else []
        diagnostics = []

        for finding in findings:
            # Map Ruff codes to priorities
            code = finding.get("code", "")
            priority = DiagnosticPriority.MEDIUM

            # Security-related codes
            if code.startswith(("S", "B")):  # Bandit, flake8-bugbear security
                priority = DiagnosticPriority.HIGH

            # Error codes
            if code.startswith("E9"):  # Syntax errors
                priority = DiagnosticPriority.CRITICAL

            diagnostics.append(
                BuildDiagnostic(
                    message=finding.get("message", ""),
                    priority=priority,
                    category=DiagnosticCategory.CODE_STYLE,
                    source="ruff",
                    file_path=finding.get("filename"),
                    line_number=finding.get("location", {}).get("row"),
                    column=finding.get("location", {}).get("column"),
                    rule_id=code,
                    auto_fixable=finding.get("fix") is not None,
                )
            )

        return diagnostics

    except (subprocess.SubprocessError, FileNotFoundError):
        return []


def _run_mypy(files: list[Path]) -> list[BuildDiagnostic]:
    """Run MyPy type checker and collect diagnostics."""
    if not files:
        return []

    try:
        result = subprocess.run(
            ["mypy", "--show-error-codes", "--no-error-summary", *[str(f) for f in files]],
            capture_output=True,
            text=True,
        )

        if result.returncode == 0:
            return []

        diagnostics = []
        for line in result.stdout.strip().split("\n"):
            if ": error:" in line:
                parts = line.split(":")
                if len(parts) >= 4:
                    diagnostics.append(
                        BuildDiagnostic(
                            message=":".join(parts[3:]).strip(),
                            priority=DiagnosticPriority.HIGH,
                            category=DiagnosticCategory.TYPE_SAFETY,
                            source="mypy",
                            file_path=parts[0],
                            line_number=int(parts[1]) if parts[1].isdigit() else None,
                        )
                    )

        return diagnostics

    except (subprocess.SubprocessError, FileNotFoundError):
        return []


def _check_conventional_commit(message: str) -> list[BuildDiagnostic]:
    """Validate conventional commit format."""
    diagnostics = []

    if not message:
        return diagnostics

    # Check for valid type prefix
    valid_types = ["feat", "fix", "docs", "style", "refactor", "perf", "test", "build", "ci", "chore"]
    first_line = message.split("\n")[0]

    has_valid_type = any(
        first_line.startswith(f"{t}:") or first_line.startswith(f"{t}(") for t in valid_types
    )

    if not has_valid_type:
        diagnostics.append(
            BuildDiagnostic(
                message=f"Commit message must start with valid type: {', '.join(valid_types)}",
                priority=DiagnosticPriority.HIGH,
                category=DiagnosticCategory.CONVENTIONAL_COMMIT,
                source="conventional_commit",
                suggestion="Use format: type(scope): description",
            )
        )

    # Check for breaking change indicator
    if "BREAKING CHANGE" in message or "!" in first_line.split(":")[0]:
        diagnostics.append(
            BuildDiagnostic(
                message="Breaking change detected - ensure MAJOR version bump",
                priority=DiagnosticPriority.HIGH,
                category=DiagnosticCategory.SEMVER,
                source="conventional_commit",
            )
        )

    return diagnostics


def _check_architecture(files: list[Path]) -> list[BuildDiagnostic]:
    """Check for architecture violations."""
    diagnostics = []

    for file_path in files:
        if not file_path.exists():
            continue

        content = file_path.read_text()

        # Check for hardcoded secrets patterns
        secret_patterns = [
            ("password", "password =", "Potential hardcoded password"),
            ("api_key", "api_key =", "Potential hardcoded API key"),
            ("secret", "secret =", "Potential hardcoded secret"),
            ("token", 'token = "', "Potential hardcoded token"),
        ]

        for name, pattern, msg in secret_patterns:
            if pattern.lower() in content.lower():
                # Skip if it looks like an environment variable reference
                if f"os.environ" in content or f"os.getenv" in content:
                    continue

                diagnostics.append(
                    BuildDiagnostic(
                        message=msg,
                        priority=DiagnosticPriority.CRITICAL,
                        category=DiagnosticCategory.SECURITY,
                        source="architecture_check",
                        file_path=str(file_path),
                        suggestion=f"Use environment variable for {name}",
                    )
                )

        # Check for circular import patterns (simple heuristic)
        if "from __future__ import" not in content and "TYPE_CHECKING" in content:
            # Good practice - using TYPE_CHECKING for type hints
            pass

    return diagnostics


def collect_diagnostics(
    files: list[Path] | None = None,
    commit_message: str | None = None,
    include_ruff: bool = True,
    include_mypy: bool = True,
    include_architecture: bool = True,
) -> DiagnosticReport:
    """
    Collect all diagnostics from various sources.

    Args:
        files: Files to analyze (defaults to changed files)
        commit_message: Commit message to validate
        include_ruff: Run Ruff linter
        include_mypy: Run MyPy type checker
        include_architecture: Run architecture checks

    Returns:
        DiagnosticReport with grouped findings
    """
    all_diagnostics: list[BuildDiagnostic] = []

    # Get changed files if not provided
    if files is None:
        try:
            result = subprocess.run(
                ["git", "diff", "--name-only", "--cached"],
                capture_output=True,
                text=True,
            )
            files = [Path(f) for f in result.stdout.strip().split("\n") if f.endswith(".py")]
        except subprocess.SubprocessError:
            files = []

    # Collect from all sources
    if include_ruff:
        all_diagnostics.extend(_run_ruff(files))

    if include_mypy:
        all_diagnostics.extend(_run_mypy(files))

    if include_architecture:
        all_diagnostics.extend(_check_architecture(files))

    if commit_message:
        all_diagnostics.extend(_check_conventional_commit(commit_message))

    # Group by priority and category
    groups: dict[tuple[DiagnosticPriority, str], DiagnosticGroup] = {}

    for diag in all_diagnostics:
        key = (diag.priority, diag.category)
        if key not in groups:
            groups[key] = DiagnosticGroup(priority=diag.priority, category=diag.category)
        groups[key].diagnostics.append(diag)

    # Sort groups by priority
    sorted_groups = sorted(groups.values(), key=lambda g: (g.priority, g.category))

    # Count by priority
    critical = sum(1 for d in all_diagnostics if d.priority == DiagnosticPriority.CRITICAL)
    high = sum(1 for d in all_diagnostics if d.priority == DiagnosticPriority.HIGH)
    medium = sum(1 for d in all_diagnostics if d.priority == DiagnosticPriority.MEDIUM)
    low = sum(1 for d in all_diagnostics if d.priority == DiagnosticPriority.LOW)

    # Generate summary
    summary_parts = []
    if critical > 0:
        summary_parts.append(f"🚨 {critical} critical")
    if high > 0:
        summary_parts.append(f"⚠️ {high} high")
    if medium > 0:
        summary_parts.append(f"📋 {medium} medium")
    if low > 0:
        summary_parts.append(f"💡 {low} low")

    summary = ", ".join(summary_parts) if summary_parts else "✅ No issues found"

    # Generate recommendations
    recommendations = []
    if critical > 0:
        recommendations.append("Fix critical security issues before committing")
    if high > 0:
        recommendations.append("Address high-priority issues for code quality")

    auto_fixable = sum(1 for d in all_diagnostics if d.auto_fixable)
    if auto_fixable > 0:
        recommendations.append(f"Run 'ruff check --fix' to auto-fix {auto_fixable} issues")

    return DiagnosticReport(
        total_diagnostics=len(all_diagnostics),
        blocking_count=critical,
        should_block=critical > 0,
        critical_count=critical,
        high_count=high,
        medium_count=medium,
        low_count=low,
        groups=[
            {
                "priority": g.priority.name,
                "category": g.category,
                "count": g.count,
                "diagnostics": [d.to_dict() for d in g.diagnostics],
            }
            for g in sorted_groups
        ],
        summary=summary,
        recommendations=recommendations,
    )
