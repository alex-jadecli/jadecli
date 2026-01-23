#!/usr/bin/env python3
# ---
# entity_id: hook-on-task-complete
# entity_name: Task Completion Hook
# entity_type_id: hook
# entity_path: .claude/hooks/on-task-complete.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:30:00Z
# entity_hook_event: PostToolUse
# entity_hook_tool: TaskUpdate
# entity_actors: [dev, claude, taskmaster]
# ---

"""
PostToolUse Hook: Trigger review workflow when taskmaster task completes.

Chain: Task Done → Pre-commit Diagnostics → CodeRabbit → Fix Suggestions
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def log(msg: str, level: str = "info") -> None:
    """Log message with emoji prefix."""
    icons = {
        "info": "ℹ️",
        "success": "✅",
        "warning": "⚠️",
        "error": "❌",
        "task": "📋",
        "review": "🔍",
    }
    print(f"{icons.get(level, 'ℹ️')} {msg}", file=sys.stderr)


def get_changed_files() -> list[str]:
    """Get list of changed Python files."""
    try:
        # Get both staged and unstaged changes
        result = subprocess.run(
            ["git", "diff", "--name-only", "HEAD"],
            capture_output=True,
            text=True,
        )
        files = [f for f in result.stdout.strip().split("\n") if f.endswith(".py") and f]
        return files
    except Exception:
        return []


def run_quick_diagnostics(files: list[str]) -> dict:
    """Run quick diagnostics on changed files."""
    results = {
        "files_checked": len(files),
        "critical": 0,
        "high": 0,
        "medium": 0,
        "issues": [],
    }

    if not files:
        return results

    # Run ruff
    try:
        result = subprocess.run(
            ["ruff", "check", "--output-format=json", *files],
            capture_output=True,
            text=True,
        )

        if result.stdout:
            issues = json.loads(result.stdout)
            results["medium"] = len(issues)

            # Check for critical codes
            for issue in issues[:5]:
                code = issue.get("code", "")
                if code.startswith("E9"):  # Syntax errors
                    results["critical"] += 1
                elif code.startswith(("S", "B")):  # Security
                    results["high"] += 1

                results["issues"].append({
                    "file": issue.get("filename", ""),
                    "code": code,
                    "message": issue.get("message", ""),
                })

    except Exception:
        pass

    return results


def suggest_next_steps(task_subject: str, diagnostics: dict) -> list[str]:
    """Generate next step suggestions based on task and diagnostics."""
    steps = []

    if diagnostics["critical"] > 0:
        steps.append(f"🚨 Fix {diagnostics['critical']} CRITICAL issue(s) first")

    if diagnostics["high"] > 0:
        steps.append(f"⚠️ Address {diagnostics['high']} HIGH priority issue(s)")

    if diagnostics["medium"] > 0:
        steps.append(f"💡 Run 'ruff check --fix' to auto-fix {diagnostics['medium']} style issue(s)")

    # Add review steps
    steps.extend([
        "🔍 Run /pr-review-local for full diagnostics",
        "🐰 Run /coderabbit:review for AI code review",
        "📝 Create conventional commit when ready",
    ])

    return steps


def main() -> int:
    """Main hook entry point."""
    # Read hook input from stdin
    try:
        hook_input = json.loads(sys.stdin.read())
    except json.JSONDecodeError:
        return 0

    # Check if this is a TaskUpdate to "completed" status
    tool_name = hook_input.get("tool_name", "")
    tool_input = hook_input.get("tool_input", {})
    tool_output = hook_input.get("tool_output", {})

    if tool_name != "TaskUpdate":
        return 0

    new_status = tool_input.get("status", "")
    if new_status != "completed":
        return 0

    task_id = tool_input.get("taskId", "unknown")

    log(f"Task #{task_id} marked complete", "task")

    # Get changed files
    files = get_changed_files()
    log(f"Found {len(files)} changed Python file(s)", "info")

    # Run quick diagnostics
    if files:
        log("Running quick diagnostics...", "review")
        diagnostics = run_quick_diagnostics(files)

        # Report findings
        if diagnostics["critical"] > 0:
            log(f"{diagnostics['critical']} CRITICAL issue(s) detected!", "error")
        if diagnostics["high"] > 0:
            log(f"{diagnostics['high']} HIGH priority issue(s)", "warning")
        if diagnostics["medium"] > 0:
            log(f"{diagnostics['medium']} style issue(s) (auto-fixable)", "info")

        if diagnostics["critical"] == 0 and diagnostics["high"] == 0:
            log("No blocking issues found", "success")

        # Show sample issues
        for issue in diagnostics["issues"][:3]:
            log(f"  {issue['file']}: [{issue['code']}] {issue['message']}", "info")

    # Suggest next steps
    log("\n📋 Next Steps:", "info")
    steps = suggest_next_steps("task", diagnostics if files else {"critical": 0, "high": 0, "medium": 0})
    for step in steps:
        log(f"  → {step}", "info")

    return 0


if __name__ == "__main__":
    sys.exit(main())
