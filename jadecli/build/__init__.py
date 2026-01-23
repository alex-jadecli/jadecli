# ---
# entity_id: jadecli-build-init
# entity_name: JadeCLI Build Package
# entity_type_id: module
# entity_path: jadecli/build/__init__.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [DiagnosticPriority, BuildDiagnostic, DiagnosticGroup, BuildProcess]
# entity_dependencies: []
# entity_callers: [cli, workflows]
# entity_semver_impact: minor
# entity_actors: [dev, claude]
# ---

"""
Modern Build Process for JadeCLI.

Non-blocking pre-commit hooks with prioritized diagnostics:
- Priority 1 (Critical): Security issues, breaking changes
- Priority 2 (High): Architecture violations, type errors
- Priority 3 (Medium): Code style, complexity warnings
- Priority 4 (Low): Suggestions, best practices

Foundation for jade-ide (VS Code fork) and jade-cli development.
"""

from jadecli.build.diagnostics import (
    DiagnosticPriority,
    BuildDiagnostic,
    DiagnosticGroup,
    DiagnosticReport,
    collect_diagnostics,
)

from jadecli.build.process import (
    BuildProcess,
    BuildPhase,
    BuildResult,
    run_build,
)

__all__ = [
    # Diagnostics
    "DiagnosticPriority",
    "BuildDiagnostic",
    "DiagnosticGroup",
    "DiagnosticReport",
    "collect_diagnostics",
    # Build process
    "BuildProcess",
    "BuildPhase",
    "BuildResult",
    "run_build",
]
