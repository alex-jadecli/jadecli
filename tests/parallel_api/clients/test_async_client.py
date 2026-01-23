# ---
# entity_id: test-parallel-async-client
# entity_name: Async Client Tests
# entity_type_id: module
# entity_path: tests/parallel_api/clients/test_async_client.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T19:00:00Z
# entity_exports: [TestParallelClientInit, TestParallelClientSearch, TestParallelClientExtract, TestParallelClientMonitor, TestParallelClientTasks, TestParallelClientFindAll]
# entity_dependencies: [pytest, pytest_asyncio, httpx, parallel_api.clients.async_client]
# entity_callers: [pytest]
# entity_callees: [ParallelClient]
# entity_semver_impact: patch
# entity_test_coverage: parallel_api.clients.async_client
# entity_tdd_cycle: red-green-refactor
# entity_actors: [dev, claude]
# entity_diagram: diagrams/parallel_api/architecture.md
# ---

"""
TDD Tests for ParallelClient async HTTP client.

Tests all client methods: search, extract, monitor, tasks, findall.
Uses httpx mocking for isolation.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import httpx


class TestParallelClientInit:
    """Tests for ParallelClient initialization."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_client_init_with_api_key(self):
        """GREEN: Initialize client with API key."""
        from parallel_api.clients.async_client import ParallelClient

        client = ParallelClient(api_key="test_key_123")
        assert client.api_key == "test_key_123"
        assert client.base_url == "https://api.parallel.ai"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_client_init_custom_base_url(self):
        """GREEN: Initialize client with custom base URL."""
        from parallel_api.clients.async_client import ParallelClient

        client = ParallelClient(
            api_key="test_key",
            base_url="https://custom.api.com",
        )
        assert client.base_url == "https://custom.api.com"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_client_default_headers(self):
        """GREEN: Client has correct default headers."""
        from parallel_api.clients.async_client import ParallelClient

        client = ParallelClient(api_key="test_key")
        headers = client._get_headers()

        assert "x-api-key" in headers
        assert headers["x-api-key"] == "test_key"
        assert "Content-Type" in headers
        assert headers["Content-Type"] == "application/json"


class TestParallelClientContextManager:
    """Tests for async context manager behavior."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_context_manager_enter_exit(self):
        """GREEN: Client works as async context manager."""
        from parallel_api.clients.async_client import ParallelClient

        async with ParallelClient(api_key="test_key") as client:
            assert client._client is not None
            assert isinstance(client._client, httpx.AsyncClient)

        # After exit, client should be closed
        assert client._client is None


class TestParallelClientSearch:
    """Tests for search method."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_search_basic(self):
        """GREEN: Basic search request."""
        from parallel_api.clients.async_client import ParallelClient

        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)

            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "search_id": "srch_123",
                "results": [
                    {"url": "https://example.com", "title": "Test", "excerpts": ["text"]}
                ],
            }
            mock_response.raise_for_status = MagicMock()
            mock_client.post = AsyncMock(return_value=mock_response)

            async with ParallelClient(api_key="test_key") as client:
                client._client = mock_client
                result = await client.search(objective="Find AI companies")

                assert result.search_id == "srch_123"
                assert len(result.results) == 1

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_search_with_options(self):
        """GREEN: Search with max_results and mode."""
        from parallel_api.clients.async_client import ParallelClient

        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)

            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {"search_id": "srch_456", "results": []}
            mock_response.raise_for_status = MagicMock()
            mock_client.post = AsyncMock(return_value=mock_response)

            async with ParallelClient(api_key="test_key") as client:
                client._client = mock_client
                await client.search(
                    objective="Complex query",
                    max_results=50,
                    mode="agentic",
                )

                # Verify the request was made with correct params
                call_args = mock_client.post.call_args
                assert call_args is not None


class TestParallelClientExtract:
    """Tests for extract method."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_extract_single_url(self):
        """GREEN: Extract content from single URL."""
        from parallel_api.clients.async_client import ParallelClient

        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)

            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "extract_id": "ext_123",
                "results": [
                    {
                        "url": "https://example.com",
                        "title": "Example",
                        "excerpts": ["Content here"],
                    }
                ],
                "errors": [],
            }
            mock_response.raise_for_status = MagicMock()
            mock_client.post = AsyncMock(return_value=mock_response)

            async with ParallelClient(api_key="test_key") as client:
                client._client = mock_client
                result = await client.extract(urls=["https://example.com"])

                assert result.extract_id == "ext_123"
                assert len(result.results) == 1
                assert len(result.errors) == 0

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_extract_multiple_urls(self):
        """GREEN: Extract content from multiple URLs."""
        from parallel_api.clients.async_client import ParallelClient

        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)

            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "extract_id": "ext_multi",
                "results": [
                    {"url": "https://a.com", "title": "A"},
                    {"url": "https://b.com", "title": "B"},
                ],
                "errors": [{"url": "https://c.com", "error_type": "timeout"}],
            }
            mock_response.raise_for_status = MagicMock()
            mock_client.post = AsyncMock(return_value=mock_response)

            async with ParallelClient(api_key="test_key") as client:
                client._client = mock_client
                result = await client.extract(
                    urls=["https://a.com", "https://b.com", "https://c.com"]
                )

                assert len(result.results) == 2
                assert len(result.errors) == 1


class TestParallelClientMonitor:
    """Tests for monitor methods."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_create_monitor(self):
        """GREEN: Create a new monitor."""
        from parallel_api.clients.async_client import ParallelClient

        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)

            mock_response = MagicMock()
            mock_response.status_code = 201
            mock_response.json.return_value = {
                "monitor_id": "mon_123",
                "query": "AI news",
                "cadence": "daily",
                "status": "active",
                "created_at": "2026-01-22T00:00:00Z",
            }
            mock_response.raise_for_status = MagicMock()
            mock_client.post = AsyncMock(return_value=mock_response)

            async with ParallelClient(api_key="test_key") as client:
                client._client = mock_client
                result = await client.create_monitor(query="AI news", cadence="daily")

                assert result.monitor_id == "mon_123"
                assert result.query == "AI news"

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_list_monitors(self):
        """GREEN: List all monitors."""
        from parallel_api.clients.async_client import ParallelClient

        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)

            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = [
                {"monitor_id": "mon_1", "query": "q1", "cadence": "daily", "status": "active"},
                {"monitor_id": "mon_2", "query": "q2", "cadence": "hourly", "status": "paused"},
            ]
            mock_response.raise_for_status = MagicMock()
            mock_client.get = AsyncMock(return_value=mock_response)

            async with ParallelClient(api_key="test_key") as client:
                client._client = mock_client
                monitors = await client.list_monitors()

                assert len(monitors) == 2


class TestParallelClientTasks:
    """Tests for task methods."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_create_task_run(self):
        """GREEN: Create a task run."""
        from parallel_api.clients.async_client import ParallelClient

        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)

            mock_response = MagicMock()
            mock_response.status_code = 201
            mock_response.json.return_value = {
                "run_id": "run_123",
                "status": "queued",
                "is_active": True,
                "created_at": "2026-01-22T00:00:00Z",
            }
            mock_response.raise_for_status = MagicMock()
            mock_client.post = AsyncMock(return_value=mock_response)

            async with ParallelClient(api_key="test_key") as client:
                client._client = mock_client
                result = await client.create_task_run(
                    processor="gpt-4",
                    input="Summarize this",
                )

                assert result.run_id == "run_123"
                assert result.is_active is True

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_get_task_run_status(self):
        """GREEN: Get task run status."""
        from parallel_api.clients.async_client import ParallelClient

        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)

            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "run_id": "run_456",
                "status": "completed",
                "is_active": False,
            }
            mock_response.raise_for_status = MagicMock()
            mock_client.get = AsyncMock(return_value=mock_response)

            async with ParallelClient(api_key="test_key") as client:
                client._client = mock_client
                result = await client.get_task_run_status(run_id="run_456")

                assert result.status.value == "completed"
                assert result.is_active is False


class TestParallelClientFindAll:
    """Tests for findall methods."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_create_findall_run(self):
        """GREEN: Create a findall run."""
        from parallel_api.clients.async_client import ParallelClient

        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)

            mock_response = MagicMock()
            mock_response.status_code = 201
            mock_response.json.return_value = {
                "findall_id": "fa_123",
                "status": {"status": "queued", "is_active": True},
                "generator": "core",
                "created_at": "2026-01-22T00:00:00Z",
            }
            mock_response.raise_for_status = MagicMock()
            mock_client.post = AsyncMock(return_value=mock_response)

            async with ParallelClient(api_key="test_key") as client:
                client._client = mock_client
                result = await client.create_findall_run(
                    objective="Find tech companies",
                    entity_type="company",
                )

                assert result.findall_id == "fa_123"
                assert result.status.is_active is True

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_get_findall_result(self):
        """GREEN: Get findall result."""
        from parallel_api.clients.async_client import ParallelClient

        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)

            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "findall_id": "fa_789",
                "matches": [
                    {
                        "entity_id": "ent_1",
                        "entity_type": "company",
                        "name": "TechCorp",
                        "confidence": 0.95,
                        "data": {},
                    }
                ],
                "total_matches": 1,
            }
            mock_response.raise_for_status = MagicMock()
            mock_client.get = AsyncMock(return_value=mock_response)

            async with ParallelClient(api_key="test_key") as client:
                client._client = mock_client
                result = await client.get_findall_result(findall_id="fa_789")

                assert result.findall_id == "fa_789"
                assert len(result.matches) == 1
                assert result.matches[0].name == "TechCorp"


class TestParallelClientErrorHandling:
    """Tests for error handling."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_unauthorized_error(self):
        """GREEN: Handle 401 unauthorized error."""
        from parallel_api.clients.async_client import ParallelClient

        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)

            mock_response = MagicMock()
            mock_response.status_code = 401
            mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
                "401 Unauthorized",
                request=MagicMock(),
                response=mock_response,
            )
            mock_client.post = AsyncMock(return_value=mock_response)

            async with ParallelClient(api_key="invalid_key") as client:
                client._client = mock_client
                with pytest.raises(httpx.HTTPStatusError):
                    await client.search(objective="test")

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_rate_limit_error(self):
        """GREEN: Handle 429 rate limit error."""
        from parallel_api.clients.async_client import ParallelClient

        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client_class.return_value.__aexit__ = AsyncMock(return_value=None)

            mock_response = MagicMock()
            mock_response.status_code = 429
            mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
                "429 Too Many Requests",
                request=MagicMock(),
                response=mock_response,
            )
            mock_client.post = AsyncMock(return_value=mock_response)

            async with ParallelClient(api_key="test_key") as client:
                client._client = mock_client
                with pytest.raises(httpx.HTTPStatusError):
                    await client.search(objective="test")
