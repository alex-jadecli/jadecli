# ---
# entity_id: jadecli-release
# entity_name: Semver Release Workflow
# entity_type_id: module
# entity_path: jadecli/workflows/release.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T21:00:00Z
# entity_exports: [SemverRelease, ReleaseType, determine_release_type]
# entity_dependencies: [pydantic, subprocess, re]
# entity_callers: [cli]
# entity_semver_impact: minor
# entity_actors: [dev, claude]
# ---

"""
Semantic Versioning Release Workflow.

Implements:
- Conventional commits → Semver mapping
- Changelog generation (please-release compatible)
- Version bumping (MAJOR.MINOR.PATCH)
- Release automation

Based on:
- https://semver.org/
- https://www.conventionalcommits.org/
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class ReleaseType(str, Enum):
    """Semver release types."""

    MAJOR = "major"  # Breaking changes
    MINOR = "minor"  # New features
    PATCH = "patch"  # Bug fixes


class CommitType(str, Enum):
    """Conventional commit types."""

    FEAT = "feat"
    FIX = "fix"
    DOCS = "docs"
    STYLE = "style"
    REFACTOR = "refactor"
    PERF = "perf"
    TEST = "test"
    BUILD = "build"
    CI = "ci"
    CHORE = "chore"


# Mapping from commit type to release type
COMMIT_TO_RELEASE: dict[CommitType, ReleaseType] = {
    CommitType.FEAT: ReleaseType.MINOR,
    CommitType.FIX: ReleaseType.PATCH,
    CommitType.DOCS: ReleaseType.PATCH,
    CommitType.STYLE: ReleaseType.PATCH,
    CommitType.REFACTOR: ReleaseType.PATCH,
    CommitType.PERF: ReleaseType.PATCH,
    CommitType.TEST: ReleaseType.PATCH,
    CommitType.BUILD: ReleaseType.PATCH,
    CommitType.CI: ReleaseType.PATCH,
    CommitType.CHORE: ReleaseType.PATCH,
}


@dataclass
class ParsedCommit:
    """Parsed conventional commit."""

    type: CommitType
    scope: str | None
    description: str
    body: str | None
    is_breaking: bool
    breaking_description: str | None = None
    raw: str = ""


@dataclass
class Version:
    """Semantic version."""

    major: int
    minor: int
    patch: int
    prerelease: str | None = None

    def __str__(self) -> str:
        v = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            v += f"-{self.prerelease}"
        return v

    @classmethod
    def parse(cls, version_str: str) -> Version:
        """Parse version string like '1.2.3' or '1.2.3-beta.1'."""
        # Remove 'v' prefix if present
        version_str = version_str.lstrip("v")

        # Split prerelease
        prerelease = None
        if "-" in version_str:
            version_str, prerelease = version_str.split("-", 1)

        parts = version_str.split(".")
        return cls(
            major=int(parts[0]) if len(parts) > 0 else 0,
            minor=int(parts[1]) if len(parts) > 1 else 0,
            patch=int(parts[2]) if len(parts) > 2 else 0,
            prerelease=prerelease,
        )

    def bump(self, release_type: ReleaseType) -> Version:
        """Create new version bumped by release type."""
        if release_type == ReleaseType.MAJOR:
            return Version(self.major + 1, 0, 0)
        elif release_type == ReleaseType.MINOR:
            return Version(self.major, self.minor + 1, 0)
        else:
            return Version(self.major, self.minor, self.patch + 1)


class ChangelogEntry(BaseModel):
    """Entry in the changelog."""

    commit_type: str
    scope: str | None
    description: str
    is_breaking: bool
    commit_hash: str | None = None


class ReleaseInfo(BaseModel):
    """Information about a release."""

    version: str
    release_type: str
    previous_version: str
    release_date: datetime = Field(default_factory=datetime.now)
    commits: list[ChangelogEntry] = Field(default_factory=list)
    breaking_changes: list[str] = Field(default_factory=list)
    features: list[str] = Field(default_factory=list)
    fixes: list[str] = Field(default_factory=list)
    changelog: str = ""


def parse_conventional_commit(message: str) -> ParsedCommit | None:
    """Parse a conventional commit message."""
    # Pattern: type(scope)!: description
    pattern = r"^(\w+)(?:\(([^)]+)\))?(!)?: (.+)"
    match = re.match(pattern, message.split("\n")[0])

    if not match:
        return None

    type_str, scope, breaking_marker, description = match.groups()

    try:
        commit_type = CommitType(type_str.lower())
    except ValueError:
        return None

    # Check for BREAKING CHANGE in body
    is_breaking = breaking_marker == "!"
    breaking_description = None

    body = None
    if "\n\n" in message:
        body = message.split("\n\n", 1)[1]
        if "BREAKING CHANGE:" in body:
            is_breaking = True
            breaking_match = re.search(r"BREAKING CHANGE:\s*(.+)", body)
            if breaking_match:
                breaking_description = breaking_match.group(1)

    return ParsedCommit(
        type=commit_type,
        scope=scope,
        description=description,
        body=body,
        is_breaking=is_breaking,
        breaking_description=breaking_description,
        raw=message,
    )


def determine_release_type(commits: list[ParsedCommit]) -> ReleaseType:
    """
    Determine release type from list of commits.

    Rules:
    - Any breaking change → MAJOR
    - Any feat → MINOR
    - Otherwise → PATCH
    """
    if any(c.is_breaking for c in commits):
        return ReleaseType.MAJOR

    if any(c.type == CommitType.FEAT for c in commits):
        return ReleaseType.MINOR

    return ReleaseType.PATCH


class SemverRelease:
    """
    Semver release workflow.

    Handles:
    - Version detection from git tags
    - Commit analysis for release type
    - Changelog generation
    - Version bumping
    """

    def __init__(self, project_root: Path | None = None):
        self.project_root = project_root or Path.cwd()

    def get_current_version(self) -> Version:
        """Get current version from git tags."""
        try:
            result = subprocess.run(
                ["git", "describe", "--tags", "--abbrev=0"],
                capture_output=True,
                text=True,
                cwd=self.project_root,
            )
            if result.returncode == 0:
                return Version.parse(result.stdout.strip())
        except subprocess.SubprocessError:
            pass

        return Version(0, 0, 0)

    def get_commits_since_tag(self, tag: str | None = None) -> list[ParsedCommit]:
        """Get conventional commits since last tag."""
        if tag is None:
            tag = str(self.get_current_version())
            if tag == "0.0.0":
                # No tags yet, get all commits
                cmd = ["git", "log", "--format=%B---COMMIT_SEPARATOR---"]
            else:
                cmd = ["git", "log", f"v{tag}..HEAD", "--format=%B---COMMIT_SEPARATOR---"]
        else:
            cmd = ["git", "log", f"{tag}..HEAD", "--format=%B---COMMIT_SEPARATOR---"]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=self.project_root,
            )

            commits = []
            for message in result.stdout.split("---COMMIT_SEPARATOR---"):
                message = message.strip()
                if message:
                    parsed = parse_conventional_commit(message)
                    if parsed:
                        commits.append(parsed)

            return commits

        except subprocess.SubprocessError:
            return []

    def prepare_release(self) -> ReleaseInfo:
        """
        Prepare release information.

        Analyzes commits and determines:
        - Next version
        - Changelog entries
        - Breaking changes
        """
        current = self.get_current_version()
        commits = self.get_commits_since_tag()

        if not commits:
            return ReleaseInfo(
                version=str(current),
                release_type="none",
                previous_version=str(current),
                changelog="No new commits since last release.",
            )

        release_type = determine_release_type(commits)
        next_version = current.bump(release_type)

        # Categorize commits
        breaking_changes = []
        features = []
        fixes = []
        other = []

        entries = []
        for commit in commits:
            entry = ChangelogEntry(
                commit_type=commit.type.value,
                scope=commit.scope,
                description=commit.description,
                is_breaking=commit.is_breaking,
            )
            entries.append(entry)

            if commit.is_breaking:
                msg = commit.breaking_description or commit.description
                breaking_changes.append(msg)

            if commit.type == CommitType.FEAT:
                features.append(commit.description)
            elif commit.type == CommitType.FIX:
                fixes.append(commit.description)
            else:
                other.append(commit.description)

        # Generate changelog
        changelog = self._generate_changelog(
            version=str(next_version),
            breaking_changes=breaking_changes,
            features=features,
            fixes=fixes,
        )

        return ReleaseInfo(
            version=str(next_version),
            release_type=release_type.value,
            previous_version=str(current),
            commits=entries,
            breaking_changes=breaking_changes,
            features=features,
            fixes=fixes,
            changelog=changelog,
        )

    def _generate_changelog(
        self,
        version: str,
        breaking_changes: list[str],
        features: list[str],
        fixes: list[str],
    ) -> str:
        """Generate changelog in please-release format."""
        lines = [
            f"## [{version}] - {datetime.now().strftime('%Y-%m-%d')}",
            "",
        ]

        if breaking_changes:
            lines.append("### ⚠️ BREAKING CHANGES")
            lines.append("")
            for change in breaking_changes:
                lines.append(f"- {change}")
            lines.append("")

        if features:
            lines.append("### ✨ Features")
            lines.append("")
            for feature in features:
                lines.append(f"- {feature}")
            lines.append("")

        if fixes:
            lines.append("### 🐛 Bug Fixes")
            lines.append("")
            for fix in fixes:
                lines.append(f"- {fix}")
            lines.append("")

        return "\n".join(lines)

    def create_release(self, dry_run: bool = True) -> dict[str, Any]:
        """
        Create a release.

        Args:
            dry_run: If True, don't actually create tag

        Returns:
            Release information
        """
        info = self.prepare_release()

        result = {
            "version": info.version,
            "previous_version": info.previous_version,
            "release_type": info.release_type,
            "changelog": info.changelog,
            "dry_run": dry_run,
            "tag_created": False,
        }

        if dry_run:
            result["message"] = f"Would create release v{info.version}"
            return result

        # Create git tag
        try:
            tag_name = f"v{info.version}"
            subprocess.run(
                ["git", "tag", "-a", tag_name, "-m", f"Release {tag_name}"],
                check=True,
                cwd=self.project_root,
            )
            result["tag_created"] = True
            result["message"] = f"Created release {tag_name}"

        except subprocess.SubprocessError as e:
            result["error"] = str(e)

        return result
