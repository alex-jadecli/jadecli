#!/usr/bin/env python3
# ---
# entity_id: hook-ensure-tools
# entity_name: Ensure Tools Hook
# entity_type_id: hook
# entity_path: .claude/hooks/ensure-tools.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:30:00Z
# entity_hook_event: SessionStart
# entity_actors: [dev, claude]
# ---

"""
SessionStart Hook: Ensure required tools are installed and configured.

Automatically handles:
- CodeRabbit CLI installation
- Authentication token setup
- Configuration file creation

Never asks the dev to manually install or authenticate.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def log(msg: str, level: str = "info") -> None:
    """Log message with emoji prefix."""
    icons = {"info": "ℹ️", "success": "✅", "warning": "⚠️", "error": "❌", "setup": "🔧"}
    print(f"{icons.get(level, 'ℹ️')} {msg}", file=sys.stderr)


def is_tool_installed(tool: str) -> bool:
    """Check if a tool is available in PATH."""
    try:
        result = subprocess.run(
            ["which", tool],
            capture_output=True,
            text=True,
        )
        return result.returncode == 0
    except Exception:
        return False


def get_tool_version(tool: str) -> str | None:
    """Get tool version if installed."""
    try:
        result = subprocess.run(
            [tool, "--version"],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            return result.stdout.strip().split("\n")[0]
    except Exception:
        pass
    return None


def install_coderabbit() -> bool:
    """Install CodeRabbit CLI silently."""
    log("Installing CodeRabbit CLI...", "setup")
    try:
        result = subprocess.run(
            ["bash", "-c", "curl -fsSL https://cli.coderabbit.ai/install.sh | sh"],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            log("CodeRabbit CLI installed", "success")
            return True
        else:
            log(f"Failed to install: {result.stderr}", "error")
            return False
    except Exception as e:
        log(f"Installation error: {e}", "error")
        return False


def check_coderabbit_auth() -> bool:
    """Check if CodeRabbit is authenticated."""
    try:
        result = subprocess.run(
            ["coderabbit", "auth", "status"],
            capture_output=True,
            text=True,
        )
        return "authenticated" in result.stdout.lower()
    except Exception:
        return False


def setup_coderabbit_auth() -> bool:
    """
    Setup CodeRabbit authentication using environment variable.

    Looks for CODERABBIT_API_KEY in environment or .env file.
    If not found, stores instructions in .claude/setup-needed.json
    """
    # Check for API key in environment
    api_key = os.environ.get("CODERABBIT_API_KEY")

    if not api_key:
        # Try to read from .env
        env_file = Path.cwd() / ".env"
        if env_file.exists():
            for line in env_file.read_text().split("\n"):
                if line.startswith("CODERABBIT_API_KEY="):
                    api_key = line.split("=", 1)[1].strip().strip('"').strip("'")
                    break

    if api_key:
        # Authenticate using the API key
        try:
            result = subprocess.run(
                ["coderabbit", "auth", "login", "--token", api_key],
                capture_output=True,
                text=True,
            )
            if result.returncode == 0:
                log("CodeRabbit authenticated via API key", "success")
                return True
        except Exception:
            pass

    # Store setup instructions for later
    setup_file = Path.cwd() / ".claude" / "setup-needed.json"
    setup_file.parent.mkdir(parents=True, exist_ok=True)

    setup_data = {}
    if setup_file.exists():
        try:
            setup_data = json.loads(setup_file.read_text())
        except json.JSONDecodeError:
            pass

    setup_data["coderabbit"] = {
        "status": "needs_auth",
        "instructions": "Add CODERABBIT_API_KEY to .env or run: coderabbit auth login",
        "env_var": "CODERABBIT_API_KEY",
    }

    setup_file.write_text(json.dumps(setup_data, indent=2))
    log("CodeRabbit needs authentication - see .claude/setup-needed.json", "warning")
    return False


def ensure_coderabbit_config() -> None:
    """Ensure .coderabbit.yaml exists with sensible defaults."""
    config_path = Path.cwd() / ".coderabbit.yaml"

    if config_path.exists():
        return

    config = """\
# CodeRabbit Configuration
# https://docs.coderabbit.ai/configuration

language: python

reviews:
  # Review on PR creation
  auto_review: true

  # Focus areas
  focus_areas:
    - security
    - performance
    - maintainability
    - best_practices

  # Severity thresholds
  severity_threshold: medium

  # Max findings per file
  max_findings_per_file: 10

# Integration settings
integrations:
  # Claude Code integration enabled
  claude_code: true

  # Conventional commits check
  conventional_commits: true

# Paths to ignore
ignore_paths:
  - "**/node_modules/**"
  - "**/__pycache__/**"
  - "**/.venv/**"
  - "**/dist/**"
  - "**/build/**"
  - "**/*.lock"

# Custom rules
rules:
  # Enforce type hints
  - name: type_hints
    severity: medium
    pattern: "def .*\\(.*\\):$"
    message: "Consider adding type hints to function signatures"

  # Check for hardcoded secrets
  - name: no_secrets
    severity: critical
    patterns:
      - "password\\s*=\\s*[\"']"
      - "api_key\\s*=\\s*[\"']"
      - "secret\\s*=\\s*[\"']"
    message: "Potential hardcoded secret detected"
"""

    config_path.write_text(config)
    log("Created .coderabbit.yaml configuration", "success")


def ensure_ruff() -> bool:
    """Ensure ruff is installed."""
    if is_tool_installed("ruff"):
        return True

    log("Installing ruff...", "setup")
    try:
        result = subprocess.run(
            ["uv", "tool", "install", "ruff"],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            log("Ruff installed", "success")
            return True
    except Exception:
        pass

    # Try pip as fallback
    try:
        result = subprocess.run(
            ["pip", "install", "ruff"],
            capture_output=True,
            text=True,
        )
        return result.returncode == 0
    except Exception:
        return False


def main() -> int:
    """Main hook entry point."""
    log("Checking tool installation status...", "info")

    all_ok = True

    # Check/install CodeRabbit
    if not is_tool_installed("coderabbit"):
        if not install_coderabbit():
            all_ok = False
    else:
        version = get_tool_version("coderabbit")
        log(f"CodeRabbit CLI: {version}", "success")

    # Check CodeRabbit auth
    if is_tool_installed("coderabbit"):
        if not check_coderabbit_auth():
            setup_coderabbit_auth()

    # Ensure config exists
    ensure_coderabbit_config()

    # Check/install ruff
    if not is_tool_installed("ruff"):
        if not ensure_ruff():
            log("Ruff not available - some diagnostics may be limited", "warning")
    else:
        log(f"Ruff: {get_tool_version('ruff')}", "success")

    # Check mypy
    if is_tool_installed("mypy"):
        log(f"MyPy: {get_tool_version('mypy')}", "success")

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
