# ---
# entity_id: jadecli-workflows-init
# entity_name: JadeCLI Workflows Package
# entity_type_id: module
# entity_path: jadecli/workflows/__init__.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [PRWorkflow, TaskmasterIntegration, CodeRabbitChain]
# entity_dependencies: []
# entity_callers: [cli, hooks]
# entity_semver_impact: minor
# entity_actors: [dev, claude, taskmaster, coderabbit]
# ---

"""
JadeCLI Workflows - Integrated development workflows.

Chains:
- Taskmaster task completion → Pre-commit → CodeRabbit
- /pr-review-local → /pr-coderabbit-claude-local
- Conventional commits → Semver → Release

Integrates with:
- CodeRabbit CLI for automated review
- Taskmaster for task management
- Conventional commits for changelog
- Please-release for semver releases
"""

from jadecli.workflows.coderabbit_chain import (
    CodeRabbitChain,
    PRReviewWorkflow,
    ReviewChainResult,
)

from jadecli.workflows.taskmaster_integration import (
    TaskmasterIntegration,
    TaskCompletionHook,
)

from jadecli.workflows.release import (
    SemverRelease,
    ReleaseType,
    determine_release_type,
)

__all__ = [
    # CodeRabbit chain
    "CodeRabbitChain",
    "PRReviewWorkflow",
    "ReviewChainResult",
    # Taskmaster
    "TaskmasterIntegration",
    "TaskCompletionHook",
    # Release
    "SemverRelease",
    "ReleaseType",
    "determine_release_type",
]
