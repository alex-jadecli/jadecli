# ---
# entity_id: tests-conftest
# entity_name: Pytest Configuration
# entity_type_id: module
# entity_path: tests/conftest.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T19:00:00Z
# entity_exports: [mock_parallel_client, mock_settings, mock_httpx_client]
# entity_dependencies: [pytest, pytest_asyncio]
# entity_callers: [pytest]
# entity_callees: []
# entity_semver_impact: patch
# entity_test_coverage: []
# entity_actors: [dev, claude]
# ---

"""
Shared pytest configuration and fixtures.

Provides:
- TDD phase markers (@tdd_red, @tdd_green, @tdd_refactor)
- Test type markers (@unit, @integration, @slow)
- Mock fixtures for ParallelClient and settings
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime


def pytest_configure(config):
    """Register custom markers for TDD phases and test types."""
    # TDD Phase Markers
    config.addinivalue_line(
        "markers", "tdd_red: TDD Red phase - expected to fail (test first)"
    )
    config.addinivalue_line(
        "markers", "tdd_green: TDD Green phase - should pass (implementation done)"
    )
    config.addinivalue_line(
        "markers", "tdd_refactor: TDD Refactor phase - optimization"
    )

    # Test Type Markers
    config.addinivalue_line(
        "markers", "unit: Fast unit tests with no external dependencies"
    )
    config.addinivalue_line(
        "markers", "integration: Integration tests that may require API keys"
    )
    config.addinivalue_line(
        "markers", "slow: Tests that take more than 5 seconds"
    )


@pytest.fixture
def mock_settings():
    """Mock settings with test API key."""
    with patch("cli.settings.get_settings") as mock:
        settings = MagicMock()
        settings.parallel_apikey = "test_api_key_12345"
        settings.environment = "development"
        settings.max_parallel_requests = 10
        mock.return_value = settings
        yield settings


@pytest.fixture
def mock_parallel_client():
    """Mock ParallelClient for testing without API calls."""
    with patch("parallel_api.clients.async_client.ParallelClient") as mock_class:
        mock_client = MagicMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=None)

        # Mock search
        mock_client.search = AsyncMock(return_value=MagicMock(
            search_id="mock-search-id",
            results=[
                MagicMock(
                    url="https://example.com",
                    title="Mock Result",
                    excerpts=["Mock excerpt"],
                )
            ],
        ))

        # Mock extract
        mock_client.extract = AsyncMock(return_value=MagicMock(
            extract_id="mock-extract-id",
            results=[
                MagicMock(
                    url="https://example.com",
                    title="Mock Page",
                    excerpts=["Mock content"],
                    full_content=None,
                )
            ],
            errors=[],
        ))

        # Mock monitor operations
        mock_client.create_monitor = AsyncMock(return_value=MagicMock(
            monitor_id="mock-monitor-id",
            query="mock query",
            cadence=MagicMock(value="daily"),
            status=MagicMock(value="active"),
            created_at=datetime.utcnow(),
        ))
        mock_client.list_monitors = AsyncMock(return_value=[])
        mock_client.delete_monitor = AsyncMock(return_value=None)

        # Mock task operations
        mock_client.create_task_run = AsyncMock(return_value=MagicMock(
            run_id="mock-run-id",
            status=MagicMock(value="queued"),
            is_active=True,
        ))
        mock_client.get_task_run_status = AsyncMock(return_value=MagicMock(
            run_id="mock-run-id",
            status=MagicMock(value="completed"),
            is_active=False,
        ))
        mock_client.get_task_run_result = AsyncMock(return_value={
            "output": "Mock task output",
        })

        # Mock findall operations
        mock_client.create_findall_run = AsyncMock(return_value=MagicMock(
            findall_id="mock-findall-id",
            status=MagicMock(status=MagicMock(value="queued"), is_active=True),
            generator=MagicMock(value="core"),
        ))
        mock_client.get_findall_result = AsyncMock(return_value=MagicMock(
            findall_id="mock-findall-id",
            matches=[],
            total_matches=0,
        ))

        mock_class.return_value = mock_client
        yield mock_client


@pytest.fixture
def mock_httpx_client():
    """Mock httpx.AsyncClient for HTTP request testing."""
    with patch("httpx.AsyncClient") as mock_class:
        mock_client = AsyncMock()
        mock_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_class.return_value.__aexit__ = AsyncMock(return_value=None)
        yield mock_client


@pytest.fixture
def sample_search_response():
    """Sample search response data."""
    return {
        "search_id": "srch_test123",
        "results": [
            {
                "url": "https://example.com/article1",
                "title": "Test Article 1",
                "publish_date": "2026-01-22",
                "excerpts": ["This is a test excerpt."],
            },
            {
                "url": "https://example.com/article2",
                "title": "Test Article 2",
                "excerpts": ["Another test excerpt."],
            },
        ],
        "warnings": [],
    }


@pytest.fixture
def sample_extract_response():
    """Sample extract response data."""
    return {
        "extract_id": "ext_test456",
        "results": [
            {
                "url": "https://example.com/page",
                "title": "Example Page",
                "excerpts": ["Page content here."],
                "full_content": None,
            }
        ],
        "errors": [],
        "warnings": [],
    }


@pytest.fixture
def sample_monitor_response():
    """Sample monitor response data."""
    return {
        "monitor_id": "mon_test789",
        "query": "AI news",
        "cadence": "daily",
        "status": "active",
        "created_at": "2026-01-22T12:00:00Z",
        "last_run_at": None,
    }


@pytest.fixture
def sample_task_response():
    """Sample task run response data."""
    return {
        "run_id": "run_testabc",
        "status": "completed",
        "is_active": False,
        "created_at": "2026-01-22T12:00:00Z",
        "completed_at": "2026-01-22T12:01:00Z",
    }


@pytest.fixture
def sample_findall_response():
    """Sample findall response data."""
    return {
        "findall_id": "fa_testxyz",
        "matches": [
            {
                "entity_id": "ent_1",
                "entity_type": "company",
                "name": "Test Company",
                "confidence": 0.95,
                "data": {"industry": "technology"},
            }
        ],
        "total_matches": 1,
    }
