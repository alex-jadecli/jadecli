"""Tests for jade.config.flags — feature flag system."""

import json
import os
from pathlib import Path

import pytest
from jade.config.flags import (
    DEFAULT_FLAGS,
    get_flags,
    is_enabled,
    reset_cache,
)


@pytest.fixture(autouse=True)
def _clean_flags():
    """Reset flag cache before each test."""
    reset_cache()
    yield
    reset_cache()
    # Clean up any env vars we set
    for key in DEFAULT_FLAGS:
        env_key = f"JADE_FLAG_{key.upper()}"
        os.environ.pop(env_key, None)


class TestDefaultFlags:
    def test_all_defaults_are_false(self):
        flags = get_flags()
        for name, value in flags.items():
            assert value is False, f"Flag '{name}' should default to False"

    def test_expected_flags_exist(self):
        flags = get_flags()
        assert "ai_error_recovery" in flags
        assert "natural_language_dag" in flags
        assert "web_ui" in flags
        assert "docker_executor" in flags
        assert "parallel_execution" in flags
        assert "rest_api" in flags


class TestEnvironmentOverride:
    def test_env_enables_flag(self):
        os.environ["JADE_FLAG_AI_ERROR_RECOVERY"] = "1"
        reset_cache()
        assert is_enabled("ai_error_recovery") is True

    def test_env_true_string(self):
        os.environ["JADE_FLAG_WEB_UI"] = "true"
        reset_cache()
        assert is_enabled("web_ui") is True

    def test_env_false_disables(self):
        os.environ["JADE_FLAG_WEB_UI"] = "0"
        reset_cache()
        assert is_enabled("web_ui") is False

    def test_unknown_flag_returns_false(self):
        assert is_enabled("nonexistent_flag") is False


class TestFileOverride:
    def test_file_override(self, tmp_path, monkeypatch):
        # Create a flags file
        jade_home = tmp_path / ".jade"
        jade_home.mkdir()
        flags_file = jade_home / "flags.json"
        flags_file.write_text(json.dumps({"rest_api": True}))

        monkeypatch.setattr(Path, "home", lambda: tmp_path)
        reset_cache()

        assert is_enabled("rest_api") is True

    def test_env_overrides_file(self, tmp_path, monkeypatch):
        # File says True
        jade_home = tmp_path / ".jade"
        jade_home.mkdir()
        flags_file = jade_home / "flags.json"
        flags_file.write_text(json.dumps({"rest_api": True}))
        monkeypatch.setattr(Path, "home", lambda: tmp_path)

        # Env says False
        os.environ["JADE_FLAG_REST_API"] = "0"
        reset_cache()

        assert is_enabled("rest_api") is False


class TestCaching:
    def test_cache_persists(self):
        flags1 = get_flags()
        flags2 = get_flags()
        assert flags1 == flags2

    def test_reset_clears_cache(self):
        get_flags()  # warm cache
        os.environ["JADE_FLAG_WEB_UI"] = "1"
        # Without reset, still cached
        assert is_enabled("web_ui") is False
        # After reset, picks up env
        reset_cache()
        assert is_enabled("web_ui") is True
