"""Feature flags for JadeFlow.

Flags can be set via:
1. Default values (below)
2. ~/.jade/flags.json (file override)
3. Environment variables: JADE_FLAG_<NAME>=1 (highest priority)
"""

from __future__ import annotations

import json
import os
from pathlib import Path

DEFAULT_FLAGS: dict[str, bool] = {
    "ai_error_recovery": False,
    "natural_language_dag": False,
    "web_ui": False,
    "docker_executor": False,
    "parallel_execution": False,
    "rest_api": False,
}

_flags_cache: dict[str, bool] | None = None


def _load_flags() -> dict[str, bool]:
    """Load flags from defaults, file, and environment."""
    flags = dict(DEFAULT_FLAGS)

    # Override from ~/.jade/flags.json
    flags_file = Path.home() / ".jade" / "flags.json"
    if flags_file.exists():
        with open(flags_file) as f:
            file_flags = json.load(f)
            for key, value in file_flags.items():
                if key in flags:
                    flags[key] = bool(value)

    # Override from environment variables
    for key in flags:
        env_key = f"JADE_FLAG_{key.upper()}"
        env_val = os.environ.get(env_key)
        if env_val is not None:
            flags[key] = env_val.lower() in ("1", "true", "yes")

    return flags


def get_flags() -> dict[str, bool]:
    """Get all feature flags (cached after first load)."""
    global _flags_cache
    if _flags_cache is None:
        _flags_cache = _load_flags()
    return dict(_flags_cache)


def is_enabled(flag_name: str) -> bool:
    """Check if a feature flag is enabled."""
    flags = get_flags()
    return flags.get(flag_name, False)


def get_flag(flag_name: str) -> bool:
    """Alias for is_enabled."""
    return is_enabled(flag_name)


def reset_cache() -> None:
    """Reset the flags cache (useful for testing)."""
    global _flags_cache
    _flags_cache = None
