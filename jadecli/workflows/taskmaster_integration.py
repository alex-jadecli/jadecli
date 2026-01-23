# ---
# entity_id: jadecli-taskmaster-integration
# entity_name: Taskmaster Integration
# entity_type_id: module
# entity_path: jadecli/workflows/taskmaster_integration.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [TaskmasterIntegration, TaskCompletionHook]
# entity_dependencies: [pydantic]
# entity_callers: [cli, hooks]
# entity_semver_impact: minor
# entity_actors: [dev, claude, taskmaster]
# ---

"""
Taskmaster Integration for JadeCLI.

Hooks into taskmaster task completion to trigger:
- Pre-commit diagnostics
- CodeRabbit review
- Conventional commit validation
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from pydantic import BaseModel, Field

from jadecli.cache import CacheTopic, get_topic_cache


class TaskStatus(str):
    """Task status values."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"


@dataclass
class TaskCompletionEvent:
    """Event fired when a taskmaster task completes."""

    task_id: str
    task_subject: str
    task_description: str
    completed_at: datetime
    files_changed: list[str]
    commit_message: str | None = None


class TaskCompletionHook:
    """
    Hook that runs when a taskmaster task is completed.

    Triggers the review chain automatically.
    """

    def __init__(
        self,
        auto_review: bool = True,
        auto_commit: bool = False,
    ):
        self.auto_review = auto_review
        self.auto_commit = auto_commit
        self._callbacks: list[Callable[[TaskCompletionEvent], None]] = []

    def register_callback(self, callback: Callable[[TaskCompletionEvent], None]) -> None:
        """Register a callback for task completion."""
        self._callbacks.append(callback)

    def on_task_complete(self, event: TaskCompletionEvent) -> dict[str, Any]:
        """
        Handle task completion event.

        Returns dict with review results and next steps.
        """
        results = {
            "task_id": event.task_id,
            "task_subject": event.task_subject,
            "completed_at": event.completed_at.isoformat(),
            "review_triggered": False,
            "review_passed": True,
            "next_steps": [],
        }

        # Notify callbacks
        for callback in self._callbacks:
            try:
                callback(event)
            except Exception:
                pass

        if not self.auto_review:
            results["next_steps"].append("Run /pr-review-local when ready")
            return results

        # Run review chain
        from jadecli.workflows.coderabbit_chain import CodeRabbitChain, ReviewScope

        chain = CodeRabbitChain()
        review_result = chain.run_chain(scope=ReviewScope.UNCOMMITTED)

        results["review_triggered"] = True
        results["review_passed"] = review_result.should_proceed_to_pr
        results["review_summary"] = review_result.summary
        results["findings_count"] = review_result.total_findings

        if review_result.should_proceed_to_pr:
            if self.auto_commit:
                results["next_steps"].append("Auto-commit will be created")
            else:
                results["next_steps"].append("Run /commit to create commit")
                results["next_steps"].append("Run /pr-coderabbit-claude-local before PR")
        else:
            results["next_steps"].append(f"Fix {review_result.critical_count} critical issues")
            results["next_steps"].append("Run review again after fixes")

        return results


class TaskmasterIntegration:
    """
    Integration layer between Taskmaster and JadeCLI workflows.

    Provides:
    - Task completion hooks
    - Review chain integration
    - Commit message generation
    """

    def __init__(self, project_root: Path | None = None):
        self.project_root = project_root or Path.cwd()
        self.completion_hook = TaskCompletionHook()
        self._task_cache = get_topic_cache(CacheTopic.BUILD_DIAGNOSTICS, maxsize=50)

    def notify_task_complete(
        self,
        task_id: str,
        task_subject: str,
        task_description: str = "",
        files_changed: list[str] | None = None,
    ) -> dict[str, Any]:
        """
        Notify that a taskmaster task has been completed.

        Triggers the review chain and returns results.
        """
        event = TaskCompletionEvent(
            task_id=task_id,
            task_subject=task_subject,
            task_description=task_description,
            completed_at=datetime.now(),
            files_changed=files_changed or [],
        )

        return self.completion_hook.on_task_complete(event)

    def generate_commit_message(
        self,
        task_subject: str,
        task_description: str,
        files_changed: list[str],
    ) -> str:
        """
        Generate conventional commit message from task.

        Infers commit type from task subject and description.
        """
        subject_lower = task_subject.lower()

        # Infer commit type
        if any(word in subject_lower for word in ["add", "create", "implement", "new"]):
            commit_type = "feat"
        elif any(word in subject_lower for word in ["fix", "bug", "issue", "error"]):
            commit_type = "fix"
        elif any(word in subject_lower for word in ["test", "spec"]):
            commit_type = "test"
        elif any(word in subject_lower for word in ["doc", "readme", "comment"]):
            commit_type = "docs"
        elif any(word in subject_lower for word in ["refactor", "clean", "improve"]):
            commit_type = "refactor"
        elif any(word in subject_lower for word in ["perf", "optimize", "speed"]):
            commit_type = "perf"
        else:
            commit_type = "chore"

        # Extract scope from files
        scope = None
        if files_changed:
            first_file = Path(files_changed[0])
            if first_file.parts:
                scope = first_file.parts[0]

        # Build message
        if scope:
            header = f"{commit_type}({scope}): {task_subject.lower()}"
        else:
            header = f"{commit_type}: {task_subject.lower()}"

        body = ""
        if task_description:
            body = f"\n\n{task_description}"

        if files_changed:
            body += "\n\nFiles changed:\n"
            for f in files_changed[:10]:  # Limit to 10 files
                body += f"- {f}\n"

        body += "\nCo-Authored-By: Claude Opus 4.5 <noreply@anthropic.com>"

        return header + body

    def get_task_recommendations(self, task_id: str) -> list[str]:
        """Get recommendations for next steps after task completion."""
        recommendations = []

        # Check cache for recent review results
        cache_key = f"task_{task_id}"
        hit, cached = self._task_cache.get(cache_key)

        if hit and cached:
            if not cached.get("review_passed", True):
                recommendations.append("Previous review found issues - check findings")

        recommendations.extend(
            [
                "Run /pr-review-local to check code quality",
                "Use /commit to create conventional commit",
                "Run /pr-coderabbit-claude-local before creating PR",
            ]
        )

        return recommendations
