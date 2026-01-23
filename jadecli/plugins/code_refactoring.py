# ---
# entity_id: jadecli-code-refactoring
# entity_name: Code Refactoring Integration
# entity_type_id: module
# entity_path: jadecli/plugins/code_refactoring.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [CodeRefactoring]
# entity_dependencies: [pydantic, ast]
# entity_callers: [plugins, cli]
# entity_semver_impact: minor
# entity_actors: [dev, claude]
# ---

"""
Code Refactoring Integration for JadeCLI.

Based on wshobson/agents code-refactoring plugin.
Provides SOLID principles enforcement and technical debt analysis.

Features:
- /refactor-clean: Apply SOLID principles and clean code practices
- /tech-debt: Identify, quantify, and prioritize technical debt
- Code smell detection
- Design pattern suggestions
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from jadecli.cache import CacheTopic, parallel_lru_cache


class TechDebtSeverity(str, Enum):
    """Severity levels for technical debt."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class CodeSmellType(str, Enum):
    """Types of code smells."""

    LONG_METHOD = "long_method"
    LARGE_CLASS = "large_class"
    TIGHT_COUPLING = "tight_coupling"
    DUPLICATE_CODE = "duplicate_code"
    COMPLEX_CONDITIONALS = "complex_conditionals"
    DEAD_CODE = "dead_code"
    GOD_CLASS = "god_class"
    FEATURE_ENVY = "feature_envy"


class ComplexityMetrics(BaseModel):
    """Code complexity metrics."""

    cyclomatic_complexity: int = 0
    method_length: int = 0
    class_size: int = 0
    parameter_count: int = 0
    nesting_depth: int = 0

    @property
    def is_good(self) -> bool:
        return (
            self.cyclomatic_complexity < 10
            and self.method_length < 20
            and self.class_size < 200
        )

    @property
    def is_critical(self) -> bool:
        return (
            self.cyclomatic_complexity > 15
            or self.method_length > 50
            or self.class_size > 500
        )


class TechDebtItem(BaseModel):
    """Single technical debt item."""

    file_path: str
    line_number: int | None = None
    severity: TechDebtSeverity
    smell_type: CodeSmellType | None = None
    description: str
    suggestion: str = ""
    estimated_effort_hours: float = 0.0
    business_value: float = 0.0  # 1-10 scale
    risk: float = 0.0  # 1-10 scale

    @property
    def roi_score(self) -> float:
        """Calculate ROI score for prioritization."""
        if self.estimated_effort_hours == 0 or self.risk == 0:
            return 0.0
        return (self.business_value * 10) / (self.estimated_effort_hours * self.risk)


class RefactoringReport(BaseModel):
    """Report from code refactoring analysis."""

    analyzed_at: datetime = Field(default_factory=datetime.now)
    files_analyzed: int = 0
    total_issues: int = 0

    # By severity
    critical_count: int = 0
    high_count: int = 0
    medium_count: int = 0
    low_count: int = 0

    # Items
    items: list[TechDebtItem] = Field(default_factory=list)

    # Prioritized recommendations
    top_priorities: list[str] = Field(default_factory=list)

    # Summary
    summary: str = ""
    estimated_total_effort_hours: float = 0.0


@dataclass
class CodeRefactoring:
    """
    Code refactoring analysis and technical debt management.

    Implements SOLID principles checking and provides
    actionable refactoring suggestions.
    """

    project_root: Path = field(default_factory=Path.cwd)

    # Thresholds for code quality
    max_method_lines: int = 20
    max_class_lines: int = 200
    max_cyclomatic_complexity: int = 10
    max_parameters: int = 5

    @parallel_lru_cache(CacheTopic.REFACTOR_SUGGESTIONS, ttl=1800)
    def analyze_file(self, file_path: Path) -> list[TechDebtItem]:
        """Analyze a single file for technical debt."""
        items = []

        if not file_path.exists() or not file_path.suffix == ".py":
            return items

        try:
            source = file_path.read_text()
            tree = ast.parse(source)
        except (SyntaxError, UnicodeDecodeError):
            return items

        lines = source.split("\n")
        relative_path = str(file_path.relative_to(self.project_root))

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                items.extend(self._analyze_function(node, relative_path, lines))
            elif isinstance(node, ast.ClassDef):
                items.extend(self._analyze_class(node, relative_path, lines))

        return items

    def _analyze_function(
        self,
        node: ast.FunctionDef,
        file_path: str,
        lines: list[str],
    ) -> list[TechDebtItem]:
        """Analyze a function for code smells."""
        items = []

        # Calculate metrics
        func_lines = node.end_lineno - node.lineno + 1 if node.end_lineno else 0
        param_count = len(node.args.args) + len(node.args.posonlyargs) + len(node.args.kwonlyargs)

        # Check for long method
        if func_lines > self.max_method_lines:
            severity = TechDebtSeverity.HIGH if func_lines > 50 else TechDebtSeverity.MEDIUM
            items.append(
                TechDebtItem(
                    file_path=file_path,
                    line_number=node.lineno,
                    severity=severity,
                    smell_type=CodeSmellType.LONG_METHOD,
                    description=f"Method '{node.name}' has {func_lines} lines (max: {self.max_method_lines})",
                    suggestion="Extract smaller methods for distinct responsibilities",
                    estimated_effort_hours=1.0,
                    business_value=5.0,
                    risk=3.0,
                )
            )

        # Check for too many parameters
        if param_count > self.max_parameters:
            items.append(
                TechDebtItem(
                    file_path=file_path,
                    line_number=node.lineno,
                    severity=TechDebtSeverity.MEDIUM,
                    smell_type=CodeSmellType.COMPLEX_CONDITIONALS,
                    description=f"Method '{node.name}' has {param_count} parameters (max: {self.max_parameters})",
                    suggestion="Consider using a parameter object or builder pattern",
                    estimated_effort_hours=0.5,
                    business_value=4.0,
                    risk=2.0,
                )
            )

        return items

    def _analyze_class(
        self,
        node: ast.ClassDef,
        file_path: str,
        lines: list[str],
    ) -> list[TechDebtItem]:
        """Analyze a class for code smells."""
        items = []

        class_lines = node.end_lineno - node.lineno + 1 if node.end_lineno else 0
        method_count = sum(1 for n in node.body if isinstance(n, ast.FunctionDef))

        # Check for large class
        if class_lines > self.max_class_lines:
            severity = TechDebtSeverity.HIGH if class_lines > 500 else TechDebtSeverity.MEDIUM
            items.append(
                TechDebtItem(
                    file_path=file_path,
                    line_number=node.lineno,
                    severity=severity,
                    smell_type=CodeSmellType.LARGE_CLASS,
                    description=f"Class '{node.name}' has {class_lines} lines (max: {self.max_class_lines})",
                    suggestion="Consider splitting into smaller classes following Single Responsibility Principle",
                    estimated_effort_hours=2.0,
                    business_value=6.0,
                    risk=4.0,
                )
            )

        # Check for god class (too many methods)
        if method_count > 15:
            items.append(
                TechDebtItem(
                    file_path=file_path,
                    line_number=node.lineno,
                    severity=TechDebtSeverity.HIGH,
                    smell_type=CodeSmellType.GOD_CLASS,
                    description=f"Class '{node.name}' has {method_count} methods",
                    suggestion="Extract related methods into separate classes",
                    estimated_effort_hours=3.0,
                    business_value=7.0,
                    risk=5.0,
                )
            )

        return items

    def analyze_project(self) -> RefactoringReport:
        """Analyze entire project for technical debt."""
        all_items: list[TechDebtItem] = []
        files_analyzed = 0

        for py_file in self.project_root.rglob("*.py"):
            if any(p in py_file.parts for p in ["node_modules", ".git", "__pycache__", ".venv"]):
                continue

            items = self.analyze_file(py_file)
            all_items.extend(items)
            files_analyzed += 1

        # Sort by ROI score for prioritization
        all_items.sort(key=lambda x: x.roi_score, reverse=True)

        # Count by severity
        critical = sum(1 for i in all_items if i.severity == TechDebtSeverity.CRITICAL)
        high = sum(1 for i in all_items if i.severity == TechDebtSeverity.HIGH)
        medium = sum(1 for i in all_items if i.severity == TechDebtSeverity.MEDIUM)
        low = sum(1 for i in all_items if i.severity == TechDebtSeverity.LOW)

        # Total effort
        total_effort = sum(i.estimated_effort_hours for i in all_items)

        # Top priorities
        top_priorities = []
        for item in all_items[:5]:
            top_priorities.append(
                f"{item.file_path}:{item.line_number or 0} - {item.description}"
            )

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

        summary = ", ".join(summary_parts) if summary_parts else "✅ No significant technical debt found"

        return RefactoringReport(
            files_analyzed=files_analyzed,
            total_issues=len(all_items),
            critical_count=critical,
            high_count=high,
            medium_count=medium,
            low_count=low,
            items=all_items,
            top_priorities=top_priorities,
            summary=summary,
            estimated_total_effort_hours=total_effort,
        )
