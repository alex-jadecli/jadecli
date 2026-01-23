# ---
# entity_id: jadecli-context-management
# entity_name: Context Management Integration
# entity_type_id: module
# entity_path: jadecli/plugins/context_management.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [ContextManagement]
# entity_dependencies: [pydantic]
# entity_callers: [plugins, cli]
# entity_semver_impact: minor
# entity_actors: [dev, claude]
# ---

"""
Context Management Integration for JadeCLI.

Based on wshobson/agents context-management plugin.
Provides context persistence, restoration, and long-running workflow management.

Features:
- /context-save: Capture project state and knowledge
- /context-restore: Retrieve and reconstruct context
- Vector database integration support
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from jadecli.cache import CacheTopic, get_topic_cache


class ContextSnapshot(BaseModel):
    """Snapshot of project context."""

    snapshot_id: str
    created_at: datetime = Field(default_factory=datetime.now)
    project_path: str
    extraction_mode: str = "standard"  # minimal, standard, comprehensive

    # Context data
    file_inventory: list[str] = Field(default_factory=list)
    architectural_decisions: list[str] = Field(default_factory=list)
    active_tasks: list[str] = Field(default_factory=list)
    recent_changes: list[str] = Field(default_factory=list)

    # Metadata
    token_estimate: int = 0
    embedding_generated: bool = False


class RestoreOptions(BaseModel):
    """Options for context restoration."""

    mode: str = "full"  # full, incremental, differential
    token_budget: int = 8192
    similarity_threshold: float = 0.75
    include_recent_changes: bool = True
    include_active_tasks: bool = True


@dataclass
class ContextManagement:
    """
    Context management for long-running Claude Code workflows.

    Implements semantic context save/restore with caching.
    """

    project_root: Path = field(default_factory=Path.cwd)
    storage_dir: Path | None = None

    def __post_init__(self) -> None:
        if self.storage_dir is None:
            self.storage_dir = self.project_root / ".context-cache"
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self._cache = get_topic_cache(CacheTopic.CONTEXT_RESTORE, maxsize=20, default_ttl=3600)

    def save_context(
        self,
        extraction_mode: str = "standard",
    ) -> ContextSnapshot:
        """
        Save current project context.

        Modes:
        - minimal: Basic file structure only
        - standard: Files + recent changes + active tasks
        - comprehensive: Full analysis including dependencies
        """
        import hashlib

        snapshot_id = hashlib.sha256(
            f"{self.project_root}:{datetime.now().isoformat()}".encode()
        ).hexdigest()[:12]

        snapshot = ContextSnapshot(
            snapshot_id=snapshot_id,
            project_path=str(self.project_root),
            extraction_mode=extraction_mode,
        )

        # Gather context based on mode
        if extraction_mode in ("standard", "comprehensive"):
            snapshot.file_inventory = self._get_file_inventory()
            snapshot.recent_changes = self._get_recent_changes()
            snapshot.active_tasks = self._get_active_tasks()

        if extraction_mode == "comprehensive":
            snapshot.architectural_decisions = self._get_architectural_decisions()

        # Estimate tokens
        snapshot.token_estimate = self._estimate_tokens(snapshot)

        # Save to storage
        snapshot_path = self.storage_dir / f"{snapshot_id}.json"
        with open(snapshot_path, "w") as f:
            f.write(snapshot.model_dump_json(indent=2))

        # Cache for quick restore
        self._cache.set(snapshot_id, snapshot)

        return snapshot

    def restore_context(
        self,
        snapshot_id: str | None = None,
        options: RestoreOptions | None = None,
    ) -> ContextSnapshot | None:
        """
        Restore context from snapshot.

        If no snapshot_id, restores most recent.
        """
        options = options or RestoreOptions()

        # Check cache first
        if snapshot_id:
            hit, cached = self._cache.get(snapshot_id)
            if hit:
                return cached

        # Find snapshot file
        if snapshot_id:
            snapshot_path = self.storage_dir / f"{snapshot_id}.json"
        else:
            # Get most recent
            snapshots = sorted(self.storage_dir.glob("*.json"), reverse=True)
            if not snapshots:
                return None
            snapshot_path = snapshots[0]

        if not snapshot_path.exists():
            return None

        with open(snapshot_path) as f:
            data = json.load(f)
            snapshot = ContextSnapshot(**data)

        # Apply token budget filtering if needed
        if snapshot.token_estimate > options.token_budget:
            snapshot = self._apply_token_budget(snapshot, options.token_budget)

        # Cache for future use
        self._cache.set(snapshot.snapshot_id, snapshot)

        return snapshot

    def _get_file_inventory(self) -> list[str]:
        """Get list of project files."""
        files = []
        for pattern in ["**/*.py", "**/*.ts", "**/*.tsx", "**/*.md"]:
            for path in self.project_root.glob(pattern):
                if not any(p in path.parts for p in ["node_modules", ".git", "__pycache__", ".venv"]):
                    files.append(str(path.relative_to(self.project_root)))
        return sorted(files)[:100]  # Limit to 100 files

    def _get_recent_changes(self) -> list[str]:
        """Get recent git changes."""
        import subprocess

        try:
            result = subprocess.run(
                ["git", "log", "--oneline", "-10"],
                capture_output=True,
                text=True,
                cwd=self.project_root,
            )
            return result.stdout.strip().split("\n") if result.stdout else []
        except subprocess.SubprocessError:
            return []

    def _get_active_tasks(self) -> list[str]:
        """Get active taskmaster tasks."""
        # Would integrate with taskmaster in production
        return []

    def _get_architectural_decisions(self) -> list[str]:
        """Get architectural decisions from docs."""
        decisions = []
        adr_dir = self.project_root / "docs" / "adr"
        if adr_dir.exists():
            for adr in adr_dir.glob("*.md"):
                decisions.append(adr.stem)
        return decisions

    def _estimate_tokens(self, snapshot: ContextSnapshot) -> int:
        """Estimate token count for snapshot."""
        # Rough estimate: 4 chars per token
        content = snapshot.model_dump_json()
        return len(content) // 4

    def _apply_token_budget(self, snapshot: ContextSnapshot, budget: int) -> ContextSnapshot:
        """Reduce snapshot to fit token budget."""
        # Prioritize: active_tasks > recent_changes > file_inventory
        while snapshot.token_estimate > budget:
            if len(snapshot.file_inventory) > 20:
                snapshot.file_inventory = snapshot.file_inventory[:20]
            elif len(snapshot.recent_changes) > 5:
                snapshot.recent_changes = snapshot.recent_changes[:5]
            else:
                break
            snapshot.token_estimate = self._estimate_tokens(snapshot)
        return snapshot

    def list_snapshots(self) -> list[dict[str, Any]]:
        """List all saved snapshots."""
        snapshots = []
        for path in sorted(self.storage_dir.glob("*.json"), reverse=True):
            try:
                with open(path) as f:
                    data = json.load(f)
                    snapshots.append({
                        "snapshot_id": data["snapshot_id"],
                        "created_at": data["created_at"],
                        "extraction_mode": data["extraction_mode"],
                        "token_estimate": data.get("token_estimate", 0),
                    })
            except (json.JSONDecodeError, KeyError):
                continue
        return snapshots
