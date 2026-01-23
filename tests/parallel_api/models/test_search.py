# ---
# entity_id: test-parallel-search-models
# entity_name: Search Model Tests
# entity_type_id: module
# entity_path: tests/parallel_api/models/test_search.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T19:00:00Z
# entity_exports: [TestSearchRequest, TestSearchResponse, TestSearchResult, TestSearchMode]
# entity_dependencies: [pytest, parallel_api.models.search]
# entity_callers: [pytest]
# entity_callees: [SearchRequest, SearchResponse, SearchResult, SearchMode]
# entity_semver_impact: patch
# entity_test_coverage: parallel_api.models.search
# entity_tdd_cycle: red-green-refactor
# entity_actors: [dev, claude]
# entity_diagram: diagrams/parallel_api/search_sequence.md
# ---

"""
TDD Tests for Search Pydantic models.

Tests SearchRequest, SearchResponse, SearchResult, SearchMode,
SourcePolicy, and related models.
"""

import pytest
from pydantic import ValidationError


class TestSearchMode:
    """Tests for SearchMode enum."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_one_shot_mode(self):
        """GREEN: One-shot search mode."""
        from parallel_api.models.search import SearchMode

        mode = SearchMode.ONE_SHOT
        assert mode.value == "one-shot"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_agentic_mode(self):
        """GREEN: Agentic search mode."""
        from parallel_api.models.search import SearchMode

        mode = SearchMode.AGENTIC
        assert mode.value == "agentic"


class TestSearchRequest:
    """Tests for SearchRequest model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_with_objective(self):
        """GREEN: Create request with objective."""
        from parallel_api.models.search import SearchRequest

        request = SearchRequest(objective="Find AI companies")

        assert request.objective == "Find AI companies"
        assert request.max_results == 10  # Default

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_with_search_queries(self):
        """GREEN: Create request with explicit search queries."""
        from parallel_api.models.search import SearchRequest

        request = SearchRequest(
            search_queries=["AI startups 2026", "machine learning companies"]
        )

        assert len(request.search_queries) == 2

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_with_max_results(self):
        """GREEN: Create request with custom max_results."""
        from parallel_api.models.search import SearchRequest

        request = SearchRequest(
            objective="Tech news",
            max_results=50,
        )

        assert request.max_results == 50

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_max_results_limit(self):
        """GREEN: Max results has upper limit."""
        from parallel_api.models.search import SearchRequest

        # Should accept 100 (the max)
        request = SearchRequest(
            objective="Test",
            max_results=100,
        )
        assert request.max_results == 100

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_mode_one_shot(self):
        """GREEN: Create request with one-shot mode."""
        from parallel_api.models.search import SearchRequest, SearchMode

        request = SearchRequest(
            objective="Quick search",
            mode=SearchMode.ONE_SHOT,
        )

        assert request.mode == SearchMode.ONE_SHOT

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_mode_agentic(self):
        """GREEN: Create request with agentic mode."""
        from parallel_api.models.search import SearchRequest, SearchMode

        request = SearchRequest(
            objective="Complex research task",
            mode=SearchMode.AGENTIC,
        )

        assert request.mode == SearchMode.AGENTIC

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_with_source_policy(self):
        """GREEN: Create request with source policy."""
        from parallel_api.models.search import SearchRequest, SourcePolicy

        request = SearchRequest(
            objective="Tech news",
            source_policy=SourcePolicy(
                allowed_domains=["techcrunch.com", "wired.com"],
            ),
        )

        assert len(request.source_policy.allowed_domains) == 2


class TestSearchResponse:
    """Tests for SearchResponse model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_response_with_results(self):
        """GREEN: Response with search results."""
        from parallel_api.models.search import SearchResponse, SearchResult

        response = SearchResponse(
            search_id="srch_123",
            results=[
                SearchResult(
                    url="https://example.com",
                    title="Example Result",
                    excerpts=["Test excerpt"],
                ),
            ],
        )

        assert response.search_id == "srch_123"
        assert len(response.results) == 1

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_response_empty_results(self):
        """GREEN: Response with no results."""
        from parallel_api.models.search import SearchResponse

        response = SearchResponse(
            search_id="srch_456",
            results=[],
        )

        assert len(response.results) == 0

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_response_with_warnings(self):
        """GREEN: Response with warnings."""
        from parallel_api.models.search import SearchResponse

        response = SearchResponse(
            search_id="srch_789",
            results=[],
            warnings=[{"type": "rate_limit", "message": "Approaching limit"}],
        )

        assert len(response.warnings) == 1

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_response_serialization(self):
        """GREEN: Response serializes correctly."""
        from parallel_api.models.search import SearchResponse, SearchResult

        response = SearchResponse(
            search_id="srch_serial",
            results=[
                SearchResult(url="https://example.com", title="Test"),
            ],
        )

        data = response.model_dump()
        assert data["search_id"] == "srch_serial"
        assert len(data["results"]) == 1


class TestSearchResult:
    """Tests for SearchResult model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_result_minimal(self):
        """GREEN: Result with minimal fields."""
        from parallel_api.models.search import SearchResult

        result = SearchResult(url="https://example.com")

        assert result.url == "https://example.com"
        assert result.title is None
        assert result.publish_date is None
        assert result.excerpts is None

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_result_with_title(self):
        """GREEN: Result with title."""
        from parallel_api.models.search import SearchResult

        result = SearchResult(
            url="https://example.com",
            title="Example Article",
        )

        assert result.title == "Example Article"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_result_with_publish_date(self):
        """GREEN: Result with publish date."""
        from parallel_api.models.search import SearchResult

        result = SearchResult(
            url="https://example.com",
            title="News Article",
            publish_date="2026-01-22",
        )

        assert result.publish_date == "2026-01-22"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_result_with_excerpts(self):
        """GREEN: Result with excerpts."""
        from parallel_api.models.search import SearchResult

        result = SearchResult(
            url="https://example.com",
            title="Article",
            excerpts=["First excerpt", "Second excerpt", "Third excerpt"],
        )

        assert len(result.excerpts) == 3

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_result_full(self):
        """GREEN: Result with all fields."""
        from parallel_api.models.search import SearchResult

        result = SearchResult(
            url="https://news.example.com/article",
            title="Breaking News: AI Advances",
            publish_date="2026-01-22",
            excerpts=[
                "AI technology continues to advance rapidly...",
                "Industry experts predict significant changes...",
            ],
        )

        assert result.url == "https://news.example.com/article"
        assert result.title == "Breaking News: AI Advances"
        assert result.publish_date == "2026-01-22"
        assert len(result.excerpts) == 2


class TestSourcePolicy:
    """Tests for SourcePolicy model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_allowed_domains(self):
        """GREEN: Source policy with allowed domains."""
        from parallel_api.models.search import SourcePolicy

        policy = SourcePolicy(
            allowed_domains=["example.com", "trusted.org"],
        )

        assert len(policy.allowed_domains) == 2
        assert "example.com" in policy.allowed_domains

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_blocked_domains(self):
        """GREEN: Source policy with blocked domains."""
        from parallel_api.models.search import SourcePolicy

        policy = SourcePolicy(
            blocked_domains=["spam.com", "untrusted.net"],
        )

        assert len(policy.blocked_domains) == 2

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_empty_policy(self):
        """GREEN: Empty source policy (no restrictions)."""
        from parallel_api.models.search import SourcePolicy

        policy = SourcePolicy()

        assert policy.allowed_domains is None or len(policy.allowed_domains) == 0
        assert policy.blocked_domains is None or len(policy.blocked_domains) == 0
