# ---
# entity_id: jadecli-settings
# entity_name: JadeCLI Settings
# entity_type_id: module
# entity_path: jadecli/settings.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T22:00:00Z
# entity_exports: [Settings, get_settings]
# entity_dependencies: [pydantic_settings, pathlib]
# entity_callers: [cli, workflows, plugins]
# entity_semver_impact: minor
# entity_actors: [dev, claude]
# ---

"""
JadeCLI Settings - Centralized configuration via pydantic-settings.

All service API keys follow the pattern: <SERVICE_NAME>_API_KEY
Environment variables are loaded from .env file.

Usage:
    from jadecli.settings import get_settings

    settings = get_settings()
    api_key = settings.coderabbit_api_key
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    JadeCLI configuration settings.

    All settings can be overridden via environment variables.
    API keys follow the pattern: <SERVICE_NAME>_API_KEY
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="",  # No prefix - use exact names
        case_sensitive=False,
        extra="ignore",
    )

    # ==========================================================================
    # Service API Keys (pattern: <SERVICE_NAME>_API_KEY)
    # ==========================================================================

    # CodeRabbit - AI code review
    coderabbit_api_key: SecretStr = Field(
        default=SecretStr(""),
        description="CodeRabbit API key for AI code review",
    )

    # Parallel AI - Structured LLM outputs
    parallel_ai_api_key: SecretStr = Field(
        default=SecretStr(""),
        description="Parallel AI API key for structured outputs",
    )

    # Claude/Anthropic - Primary AI assistant
    anthropic_api_key: SecretStr = Field(
        default=SecretStr(""),
        description="Anthropic API key for Claude",
    )

    # OpenAI - Alternative LLM provider
    openai_api_key: SecretStr = Field(
        default=SecretStr(""),
        description="OpenAI API key",
    )

    # GitHub - Repository operations
    github_token: SecretStr = Field(
        default=SecretStr(""),
        description="GitHub personal access token",
    )

    # ==========================================================================
    # Project Settings
    # ==========================================================================

    # Project root directory
    project_root: Path = Field(
        default_factory=Path.cwd,
        description="Project root directory",
    )

    # Environment (development, staging, production)
    environment: str = Field(
        default="development",
        description="Runtime environment",
    )

    # Debug mode
    debug: bool = Field(
        default=False,
        description="Enable debug mode",
    )

    # ==========================================================================
    # Build & Diagnostics Settings
    # ==========================================================================

    # Diagnostics blocking behavior
    diagnostics_block_on_critical: bool = Field(
        default=True,
        description="Block commits on CRITICAL issues",
    )

    diagnostics_block_on_high: bool = Field(
        default=False,
        description="Block commits on HIGH priority issues",
    )

    # Auto-fix settings
    auto_fix_enabled: bool = Field(
        default=True,
        description="Enable auto-fix for linting issues",
    )

    auto_fix_max_iterations: int = Field(
        default=3,
        description="Maximum auto-fix iterations",
    )

    # ==========================================================================
    # Cache Settings
    # ==========================================================================

    # Cache directory
    cache_dir: Path = Field(
        default=Path.home() / ".cache" / "jadecli",
        description="Cache directory for LRU caches",
    )

    # Default cache TTL in seconds
    cache_default_ttl: int = Field(
        default=3600,
        description="Default cache TTL in seconds",
    )

    # Maximum cache size per topic
    cache_max_size: int = Field(
        default=128,
        description="Maximum entries per cache topic",
    )

    # ==========================================================================
    # CodeRabbit Settings
    # ==========================================================================

    coderabbit_auto_review: bool = Field(
        default=True,
        description="Automatically run CodeRabbit review on task completion",
    )

    coderabbit_severity_threshold: str = Field(
        default="medium",
        description="Minimum severity to report (low, medium, high, critical)",
    )

    # ==========================================================================
    # Workflow Settings
    # ==========================================================================

    # Default base branch for PRs
    pr_base_branch: str = Field(
        default="main",
        description="Default base branch for pull requests",
    )

    # Auto-submit PR after successful review
    pr_auto_submit: bool = Field(
        default=False,
        description="Automatically create PR after successful review chain",
    )

    # ==========================================================================
    # Validation
    # ==========================================================================

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        """Validate environment value."""
        allowed = {"development", "staging", "production", "test"}
        if v.lower() not in allowed:
            raise ValueError(f"environment must be one of: {allowed}")
        return v.lower()

    @field_validator("coderabbit_severity_threshold")
    @classmethod
    def validate_severity(cls, v: str) -> str:
        """Validate severity threshold."""
        allowed = {"low", "medium", "high", "critical"}
        if v.lower() not in allowed:
            raise ValueError(f"severity must be one of: {allowed}")
        return v.lower()

    # ==========================================================================
    # Helper Methods
    # ==========================================================================

    def has_coderabbit_key(self) -> bool:
        """Check if CodeRabbit API key is configured."""
        return bool(self.coderabbit_api_key.get_secret_value())

    def has_parallel_ai_key(self) -> bool:
        """Check if Parallel AI API key is configured."""
        return bool(self.parallel_ai_api_key.get_secret_value())

    def get_api_key(self, service: str) -> str | None:
        """Get API key for a service by name."""
        key_attr = f"{service.lower().replace('-', '_')}_api_key"
        if hasattr(self, key_attr):
            secret = getattr(self, key_attr)
            if isinstance(secret, SecretStr):
                value = secret.get_secret_value()
                return value if value else None
        return None

    def to_safe_dict(self) -> dict[str, Any]:
        """Export settings as dict with secrets masked."""
        data = {}
        for field_name, field_info in self.model_fields.items():
            value = getattr(self, field_name)
            if isinstance(value, SecretStr):
                # Mask secrets
                secret_value = value.get_secret_value()
                if secret_value:
                    data[field_name] = f"{secret_value[:4]}...{secret_value[-4:]}"
                else:
                    data[field_name] = "<not set>"
            elif isinstance(value, Path):
                data[field_name] = str(value)
            else:
                data[field_name] = value
        return data


@lru_cache
def get_settings() -> Settings:
    """
    Get cached settings instance.

    Settings are loaded once and cached for the process lifetime.
    """
    return Settings()


def reload_settings() -> Settings:
    """
    Reload settings (clears cache).

    Use when .env file has been modified.
    """
    get_settings.cache_clear()
    return get_settings()
