# ---
# entity_id: test-parallel-extract-models
# entity_name: Extract Model Tests
# entity_type_id: module
# entity_path: tests/parallel_api/models/test_extract.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T19:00:00Z
# entity_exports: [TestExtractRequest, TestExtractResponse, TestExtractResult, TestExtractError]
# entity_dependencies: [pytest, parallel_api.models.extract]
# entity_callers: [pytest]
# entity_callees: [ExtractRequest, ExtractResponse, ExtractResult, ExtractError]
# entity_semver_impact: patch
# entity_test_coverage: parallel_api.models.extract
# entity_tdd_cycle: red-green-refactor
# entity_actors: [dev, claude]
# entity_diagram: diagrams/parallel_api/extract_sequence.md
# ---

"""
TDD Tests for Extract Pydantic models.

Tests ExtractRequest, ExtractResponse, ExtractResult, ExtractError,
FetchPolicy, and ExcerptSettings models.
"""

import pytest
from pydantic import ValidationError


class TestExtractRequest:
    """Tests for ExtractRequest model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_minimal_request(self):
        """GREEN: Create request with only required fields."""
        from parallel_api.models.extract import ExtractRequest

        request = ExtractRequest(urls=["https://example.com"])

        assert request.urls == ["https://example.com"]
        assert request.objective is None
        assert request.excerpts is True  # Default

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_request_with_objective(self):
        """GREEN: Create request with objective."""
        from parallel_api.models.extract import ExtractRequest

        request = ExtractRequest(
            urls=["https://example.com"],
            objective="Find pricing information",
        )

        assert request.objective == "Find pricing information"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_request_multiple_urls(self):
        """GREEN: Create request with multiple URLs."""
        from parallel_api.models.extract import ExtractRequest

        urls = [
            "https://example.com/page1",
            "https://example.com/page2",
            "https://example.com/page3",
        ]
        request = ExtractRequest(urls=urls)

        assert len(request.urls) == 3

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_request_with_fetch_policy(self):
        """GREEN: Create request with fetch policy."""
        from parallel_api.models.extract import ExtractRequest, FetchPolicy

        request = ExtractRequest(
            urls=["https://example.com"],
            fetch_policy=FetchPolicy(
                max_age_seconds=600,
                timeout_seconds=30,
            ),
        )

        assert request.fetch_policy.max_age_seconds == 600
        assert request.fetch_policy.timeout_seconds == 30

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_request_empty_urls_fails(self):
        """GREEN: Empty URLs list should fail validation."""
        from parallel_api.models.extract import ExtractRequest

        with pytest.raises(ValidationError):
            ExtractRequest(urls=[])

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_request_full_content_option(self):
        """GREEN: Request with full_content enabled."""
        from parallel_api.models.extract import ExtractRequest

        request = ExtractRequest(
            urls=["https://example.com"],
            full_content=True,
        )

        assert request.full_content is True


class TestExtractResponse:
    """Tests for ExtractResponse model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_response_with_results(self):
        """GREEN: Response with successful results."""
        from parallel_api.models.extract import ExtractResponse, ExtractResult

        response = ExtractResponse(
            extract_id="ext_123",
            results=[
                ExtractResult(
                    url="https://example.com",
                    title="Example Page",
                    excerpts=["Content excerpt"],
                )
            ],
            errors=[],
        )

        assert response.extract_id == "ext_123"
        assert len(response.results) == 1
        assert len(response.errors) == 0

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_response_with_errors(self):
        """GREEN: Response with extraction errors."""
        from parallel_api.models.extract import ExtractResponse, ExtractError

        response = ExtractResponse(
            extract_id="ext_456",
            results=[],
            errors=[
                ExtractError(
                    url="https://blocked.com",
                    error_type="blocked",
                    http_status_code=403,
                )
            ],
        )

        assert len(response.results) == 0
        assert len(response.errors) == 1
        assert response.errors[0].error_type == "blocked"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_response_mixed_results_and_errors(self):
        """GREEN: Response with both results and errors."""
        from parallel_api.models.extract import (
            ExtractResponse, ExtractResult, ExtractError
        )

        response = ExtractResponse(
            extract_id="ext_789",
            results=[
                ExtractResult(url="https://ok.com", title="OK"),
            ],
            errors=[
                ExtractError(url="https://fail.com", error_type="timeout"),
            ],
        )

        assert len(response.results) == 1
        assert len(response.errors) == 1


class TestExtractResult:
    """Tests for ExtractResult model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_result_minimal(self):
        """GREEN: Result with minimal fields."""
        from parallel_api.models.extract import ExtractResult

        result = ExtractResult(url="https://example.com")

        assert result.url == "https://example.com"
        assert result.title is None
        assert result.excerpts is None
        assert result.full_content is None

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_result_with_excerpts(self):
        """GREEN: Result with excerpts."""
        from parallel_api.models.extract import ExtractResult

        result = ExtractResult(
            url="https://example.com",
            title="Test Page",
            excerpts=["First excerpt", "Second excerpt"],
        )

        assert result.title == "Test Page"
        assert len(result.excerpts) == 2

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_result_with_full_content(self):
        """GREEN: Result with full content."""
        from parallel_api.models.extract import ExtractResult

        result = ExtractResult(
            url="https://example.com",
            title="Full Page",
            full_content="This is the full page content...",
        )

        assert result.full_content is not None
        assert len(result.full_content) > 0


class TestExtractError:
    """Tests for ExtractError model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_error_timeout(self):
        """GREEN: Timeout error."""
        from parallel_api.models.extract import ExtractError

        error = ExtractError(
            url="https://slow.com",
            error_type="timeout",
        )

        assert error.error_type == "timeout"
        assert error.http_status_code is None

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_error_with_status_code(self):
        """GREEN: Error with HTTP status code."""
        from parallel_api.models.extract import ExtractError

        error = ExtractError(
            url="https://notfound.com",
            error_type="http_error",
            http_status_code=404,
        )

        assert error.http_status_code == 404

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_error_with_content(self):
        """GREEN: Error with error content."""
        from parallel_api.models.extract import ExtractError

        error = ExtractError(
            url="https://error.com",
            error_type="parse_error",
            content="Invalid HTML structure",
        )

        assert error.content == "Invalid HTML structure"


class TestFetchPolicy:
    """Tests for FetchPolicy model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_default_fetch_policy(self):
        """GREEN: Default fetch policy values."""
        from parallel_api.models.extract import FetchPolicy

        policy = FetchPolicy()

        assert policy.max_age_seconds is None
        assert policy.timeout_seconds is None
        assert policy.disable_cache_fallback is None

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_custom_fetch_policy(self):
        """GREEN: Custom fetch policy."""
        from parallel_api.models.extract import FetchPolicy

        policy = FetchPolicy(
            max_age_seconds=3600,
            timeout_seconds=60,
            disable_cache_fallback=True,
        )

        assert policy.max_age_seconds == 3600
        assert policy.timeout_seconds == 60
        assert policy.disable_cache_fallback is True


class TestExcerptSettings:
    """Tests for ExcerptSettings model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_excerpt_settings_defaults(self):
        """GREEN: Default excerpt settings."""
        from parallel_api.models.extract import ExcerptSettings

        settings = ExcerptSettings()

        assert settings.max_chars_per_result is None
        assert settings.max_chars_total is None

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_excerpt_settings_custom(self):
        """GREEN: Custom excerpt settings."""
        from parallel_api.models.extract import ExcerptSettings

        settings = ExcerptSettings(
            max_chars_per_result=500,
            max_chars_total=5000,
        )

        assert settings.max_chars_per_result == 500
        assert settings.max_chars_total == 5000
