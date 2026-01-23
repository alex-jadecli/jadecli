#!/usr/bin/env python3
# ---
# entity_id: hook-pre-commit-diagnostics
# entity_name: Pre-Commit Diagnostics Hook
# entity_type_id: hook
# entity_path: .claude/hooks/pre-commit-diagnostics.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:30:00Z
# entity_hook_event: PreToolUse
# entity_hook_tool: Bash
# entity_actors: [dev, claude]
# ---

"""
PreToolUse Hook: Run diagnostics before git commit.

Triggers when Claude executes 'git commit' commands.
Provides priority-based diagnostics without blocking (except CRITICAL).
"""

from __future__ import annotations

import json
import os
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
        "critical": "🚨",
        "check": "🔍",
    }
    print(f"{icons.get(level, 'ℹ️')} {msg}", file=sys.stderr)


def get_staged_files() -> list[str]:
    """Get list of staged Python files."""
    try:
        result = subprocess.run(
            ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
            capture_output=True,
            text=True,
        )
        files = [f for f in result.stdout.strip().split("\n") if f.endswith(".py")]
        return files
    except Exception:
        return []


def run_ruff(files: list[str]) -> dict:
    """Run ruff on staged files."""
    if not files:
        return {"count": 0, "issues": []}

    try:
        result = subprocess.run(
            ["ruff", "check", "--output-format=json", *files],
            capture_output=True,
            text=True,
        )

        if result.returncode == 0:
            return {"count": 0, "issues": []}

        issues = json.loads(result.stdout) if result.stdout else []
        return {"count": len(issues), "issues": issues[:10]}  # Limit to 10

    except Exception:
        return {"count": 0, "issues": []}


def check_secrets(files: list[str]) -> list[dict]:
    """Check for potential hardcoded secrets."""
    issues = []
    patterns = [
        ("password", "password =", "Potential hardcoded password"),
        ("api_key", "api_key =", "Potential hardcoded API key"),
        ("secret", "secret =", "Potential hardcoded secret"),
        ("token", 'token = "', "Potential hardcoded token"),
    ]

    for file_path in files:
        try:
            path = Path(file_path)
            if not path.exists():
                continue

            content = path.read_text().lower()
            for name, pattern, msg in patterns:
                if pattern.lower() in content:
                    # Skip if using env vars
                    if "os.environ" in content or "os.getenv" in content:
                        continue
                    issues.append({
                        "file": file_path,
                        "type": name,
                        "message": msg,
                        "severity": "CRITICAL",
                    })
        except Exception:
            continue

    return issues


def get_commit_message() -> str | None:
    """Get the commit message from COMMIT_EDITMSG or environment."""
    # Check for prepare-commit-msg scenario
    commit_msg_file = Path(".git/COMMIT_EDITMSG")
    if commit_msg_file.exists():
        return commit_msg_file.read_text().strip()

    # Check environment
    return os.environ.get("COMMIT_MESSAGE")


def check_conventional_commit(message: str) -> list[dict]:
    """Check if commit message follows conventional commits."""
    issues = []
    valid_types = ["feat", "fix", "docs", "style", "refactor", "perf", "test", "build", "ci", "chore"]

    first_line = message.split("\n")[0]

    has_valid_type = any(
        first_line.startswith(f"{t}:") or first_line.startswith(f"{t}(")
        for t in valid_types
    )

    if not has_valid_type:
        issues.append({
            "type": "conventional_commit",
            "message": f"Commit must start with: {', '.join(valid_types)}",
            "severity": "HIGH",
            "suggestion": "Use format: type(scope): description",
        })

    return issues


def main() -> int:
    """Main hook entry point."""
    # Read hook input from stdin
    try:
        hook_input = json.loads(sys.stdin.read())
    except json.JSONDecodeError:
        return 0

    # Check if this is a git commit command
    tool_name = hook_input.get("tool_name", "")
    tool_input = hook_input.get("tool_input", {})
    command = tool_input.get("command", "")

    if tool_name != "Bash" or "git commit" not in command:
        return 0

    log("Running pre-commit diagnostics...", "check")

    # Get staged files
    staged = get_staged_files()
    if not staged:
        log("No Python files staged", "info")
        return 0

    log(f"Checking {len(staged)} Python file(s)...", "info")

    # Run checks
    ruff_results = run_ruff(staged)
    secret_issues = check_secrets(staged)

    # Check commit message if available
    commit_msg = get_commit_message()
    commit_issues = []
    if commit_msg:
        commit_issues = check_conventional_commit(commit_msg)

    # Count by severity
    critical = len(secret_issues)
    high = len(commit_issues) + sum(1 for i in ruff_results.get("issues", []) if "E9" in str(i.get("code", "")))
    medium = ruff_results["count"] - high

    # Report
    if critical > 0:
        log(f"{critical} CRITICAL issue(s) - must fix before commit!", "critical")
        for issue in secret_issues:
            log(f"  {issue['file']}: {issue['message']}", "error")

    if high > 0:
        log(f"{high} HIGH priority issue(s)", "warning")
        for issue in commit_issues:
            log(f"  {issue['message']}", "warning")

    if medium > 0:
        log(f"{medium} code style issue(s) - run 'ruff check --fix' to auto-fix", "info")

    # Only block on CRITICAL issues
    if critical > 0:
        log("Blocking commit due to CRITICAL issues", "error")
        # Output block instruction
        result = {"decision": "block", "reason": f"{critical} critical security issue(s) detected"}
        print(json.dumps(result))
        return 1

    log("Pre-commit checks passed", "success")
    return 0


if __name__ == "__main__":
    sys.exit(main())
