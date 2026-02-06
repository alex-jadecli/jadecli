"""Application settings for JadeFlow."""

from __future__ import annotations

from pathlib import Path

# Default paths
JADE_HOME = Path.home() / ".jade"
JADE_DB_PATH = JADE_HOME / "jadeflow.db"
JADE_LOG_PATH = JADE_HOME / "logs"
JADE_FLAGS_PATH = JADE_HOME / "flags.json"


def ensure_jade_home() -> Path:
    """Create ~/.jade directory if it doesn't exist."""
    JADE_HOME.mkdir(parents=True, exist_ok=True)
    JADE_LOG_PATH.mkdir(parents=True, exist_ok=True)
    return JADE_HOME


def get_db_url() -> str:
    """Return the SQLite database URL."""
    ensure_jade_home()
    return f"sqlite:///{JADE_DB_PATH}"
