#!/usr/bin/env python3
# ---
# entity_id: script-check-taskmaster-index
# entity_name: Taskmaster Index Validator
# entity_type_id: script
# entity_path: scripts/check-taskmaster-index.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T19:00:00Z
# entity_exports: [validate_taskmaster_index, main]
# entity_dependencies: []
# entity_callers: [pre-commit, ci]
# entity_callees: []
# entity_semver_impact: patch
# entity_actors: [dev, ci]
# ---

"""
Pre-commit hook to validate taskmaster-index.json is append-only.

Rules enforced:
1. Existing indices cannot be changed
2. Existing names cannot be changed
3. Existing aliases cannot be changed
4. New entries must be appended at the end
5. No deletions allowed

Usage:
  python scripts/check-taskmaster-index.py

Exit codes:
  0 - Valid (no breaking changes)
  1 - Invalid (breaking changes detected)
"""

import json
import subprocess
import sys
from pathlib import Path


def get_git_file_content(filepath: str, ref: str = "HEAD") -> str | None:
    """Get file content from git at specified ref."""
    try:
        result = subprocess.run(
            ["git", "show", f"{ref}:{filepath}"],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout
    except subprocess.CalledProcessError:
        return None


def validate_taskmaster_index() -> tuple[bool, list[str]]:
    """
    Validate that taskmaster-index.json follows append-only rules.

    Returns:
        (is_valid, list of error messages)
    """
    errors: list[str] = []
    index_path = ".claude/taskmaster-index.json"

    # Get current file
    current_path = Path(index_path)
    if not current_path.exists():
        return True, []  # File doesn't exist yet, OK

    with open(current_path) as f:
        current = json.load(f)

    # Get previous version from git
    previous_content = get_git_file_content(index_path)
    if previous_content is None:
        return True, []  # No previous version, OK (new file)

    try:
        previous = json.loads(previous_content)
    except json.JSONDecodeError:
        return True, []  # Previous was invalid, OK to fix

    # Check commands
    prev_commands = {c["index"]: c for c in previous.get("commands", [])}
    curr_commands = {c["index"]: c for c in current.get("commands", [])}

    # Rule 1: No deletions
    deleted_indices = set(prev_commands.keys()) - set(curr_commands.keys())
    if deleted_indices:
        errors.append(f"❌ DELETED commands at indices: {sorted(deleted_indices)}")

    # Rule 2: No modifications to existing entries
    for idx, prev_cmd in prev_commands.items():
        if idx in curr_commands:
            curr_cmd = curr_commands[idx]
            if prev_cmd["name"] != curr_cmd["name"]:
                errors.append(
                    f"❌ MODIFIED name at index {idx}: "
                    f"'{prev_cmd['name']}' → '{curr_cmd['name']}'"
                )
            if prev_cmd["alias"] != curr_cmd["alias"]:
                errors.append(
                    f"❌ MODIFIED alias at index {idx}: "
                    f"'{prev_cmd['alias']}' → '{curr_cmd['alias']}'"
                )
            if prev_cmd["command"] != curr_cmd["command"]:
                errors.append(
                    f"❌ MODIFIED command at index {idx}: "
                    f"'{prev_cmd['command']}' → '{curr_cmd['command']}'"
                )

    # Rule 3: New entries must have sequential indices
    max_prev_idx = max(prev_commands.keys()) if prev_commands else 0
    new_indices = sorted(set(curr_commands.keys()) - set(prev_commands.keys()))

    expected_next = max_prev_idx + 1
    for new_idx in new_indices:
        if new_idx != expected_next:
            errors.append(
                f"❌ NEW index {new_idx} is not sequential "
                f"(expected {expected_next})"
            )
        expected_next = new_idx + 1

    # Check agents (same rules)
    prev_agents = {a["index"]: a for a in previous.get("agents", [])}
    curr_agents = {a["index"]: a for a in current.get("agents", [])}

    deleted_agent_indices = set(prev_agents.keys()) - set(curr_agents.keys())
    if deleted_agent_indices:
        errors.append(f"❌ DELETED agents at indices: {sorted(deleted_agent_indices)}")

    for idx, prev_agent in prev_agents.items():
        if idx in curr_agents:
            curr_agent = curr_agents[idx]
            if prev_agent["name"] != curr_agent["name"]:
                errors.append(
                    f"❌ MODIFIED agent name at index {idx}: "
                    f"'{prev_agent['name']}' → '{curr_agent['name']}'"
                )

    is_valid = len(errors) == 0
    return is_valid, errors


def main() -> int:
    """Main entry point."""
    print("🔍 Checking taskmaster-index.json for breaking changes...")

    is_valid, errors = validate_taskmaster_index()

    if is_valid:
        print("✅ taskmaster-index.json is valid (append-only rules followed)")
        return 0
    else:
        print("\n⛔ BREAKING CHANGES DETECTED:")
        print("─" * 60)
        for error in errors:
            print(f"  {error}")
        print("─" * 60)
        print("\n📋 RULES:")
        print("  1. Cannot delete existing entries")
        print("  2. Cannot modify existing indices, names, or aliases")
        print("  3. New entries must be appended at the end")
        print("  4. This protects ~/.zshrc aliases from breaking")
        print("\n💡 To add new commands, append to the end of the list.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
