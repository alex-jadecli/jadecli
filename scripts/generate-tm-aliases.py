#!/usr/bin/env python3
# ---
# entity_id: script-generate-tm-aliases
# entity_name: Taskmaster Alias Generator
# entity_type_id: script
# entity_path: scripts/generate-tm-aliases.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T19:00:00Z
# entity_exports: [generate_aliases, main]
# entity_dependencies: []
# entity_callers: [dev]
# entity_callees: []
# entity_semver_impact: patch
# entity_actors: [dev]
# ---

"""
Generate zsh aliases from taskmaster-index.json.

Usage:
  python scripts/generate-tm-aliases.py > ~/.zshrc.d/taskmaster-aliases.zsh

  # Or append to ~/.zshrc:
  python scripts/generate-tm-aliases.py >> ~/.zshrc
"""

import json
from pathlib import Path


def generate_aliases() -> str:
    """Generate zsh alias definitions from taskmaster-index.json."""
    index_path = Path(__file__).parent.parent / ".claude" / "taskmaster-index.json"

    if not index_path.exists():
        return "# taskmaster-index.json not found"

    with open(index_path) as f:
        data = json.load(f)

    lines = [
        "# ═══════════════════════════════════════════════════════════════════════════",
        "# TASKMASTER ALIASES - Auto-generated from .claude/taskmaster-index.json",
        "# DO NOT EDIT MANUALLY - Run: python scripts/generate-tm-aliases.py",
        "# ═══════════════════════════════════════════════════════════════════════════",
        "",
        "# ─── Meta Aliases (frequently used) ────────────────────────────────────────",
    ]

    # Meta aliases first
    for alias, command in data.get("meta_aliases", {}).items():
        lines.append(f"alias {alias}='claude {command}'")

    lines.extend([
        "",
        "# ─── Command Aliases (tm1-tm46) ────────────────────────────────────────────",
    ])

    # Command aliases
    for cmd in data.get("commands", []):
        idx = cmd["index"]
        name = cmd["name"]
        alias = cmd["alias"]
        command = cmd["command"]
        lines.append(f"alias {alias}='claude {command}'  # {name}")

    lines.extend([
        "",
        "# ─── Agent Aliases (tma1-tma3) ─────────────────────────────────────────────",
    ])

    # Agent aliases
    for agent in data.get("agents", []):
        name = agent["name"]
        alias = agent["alias"]
        command = agent["command"]
        lines.append(f"alias {alias}='claude {command}'  # {name}")

    lines.extend([
        "",
        "# ─── Quick Reference ───────────────────────────────────────────────────────",
        "# tm   = Task status dashboard",
        "# tmh  = Help",
        "# tml  = List tasks",
        "# tmn  = Next task",
        "# tms  = Project status",
        "# tmd  = Mark done",
        "# tmw  = Mark in progress (wip)",
        "# tma  = Add task",
        "# tm18 = list-tasks, tm21 = next-task, tm24 = project-status",
        "# ═══════════════════════════════════════════════════════════════════════════",
        "",
    ])

    return "\n".join(lines)


def main():
    """Print aliases to stdout."""
    print(generate_aliases())


if __name__ == "__main__":
    main()
