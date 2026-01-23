# ---
# entity_id: test-parallel-fastapi
# entity_name: FastAPI App Tests
# entity_type_id: module
# entity_path: tests/parallel_api/test_fastapi_app.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T19:00:00Z
# entity_exports: [TestSearchEndpoint, TestExtractEndpoint, TestMonitorEndpoints, TestTaskEndpoints, TestFindAllEndpoints]
# entity_dependencies: [pytest, pytest_asyncio, httpx, parallel_api.fastapi_app]
# entity_callers: [pytest]
# entity_callees: [fastapi_app, mock_parallel_client]
# entity_semver_impact: patch
# entity_test_coverage: parallel_api.fastapi_app
# entity_tdd_cycle: red-green-refactor
# entity_actors: [dev, claude]
# entity_diagram: diagrams/parallel_api/architecture.md
# ---

"""
TDD Tests for FastAPI REST endpoints.

Tests all endpoints:
- POST /api/search
- POST /api/extract
- GET/POST/DELETE /api/monitors
- POST /api/tasks, GET /api/tasks/{run_id}
- POST /api/findall, GET /api/findall/{id}/result
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch


class TestSearchEndpoint:
    """Tests for POST /api/search endpoint."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_search_success(self):
        """GREEN: Successful search request."""
        with patch("parallel_api.fastapi_app.get_parallel_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.search = AsyncMock(return_value=MagicMock(
                search_id="srch_test",
                results=[
                    MagicMock(
                        url="https://example.com",
                        title="Test",
                        excerpts=["excerpt"],
                        model_dump=lambda: {
                            "url": "https://example.com",
                            "title": "Test",
                            "excerpts": ["excerpt"],
                        },
                    )
                ],
                model_dump=lambda: {
                    "search_id": "srch_test",
                    "results": [{"url": "https://example.com"}],
                },
            ))
            mock_get.return_value = mock_client

            from parallel_api.fastapi_app import search_endpoint
            from parallel_api.models.search import SearchRequest

            request = SearchRequest(objective="Find AI companies")
            result = await search_endpoint(request)

            assert result["search_id"] == "srch_test"

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_search_with_options(self):
        """GREEN: Search with custom options."""
        with patch("parallel_api.fastapi_app.get_parallel_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.search = AsyncMock(return_value=MagicMock(
                search_id="srch_opts",
                results=[],
                model_dump=lambda: {"search_id": "srch_opts", "results": []},
            ))
            mock_get.return_value = mock_client

            from parallel_api.fastapi_app import search_endpoint
            from parallel_api.models.search import SearchRequest, SearchMode

            request = SearchRequest(
                objective="Complex query",
                max_results=50,
                mode=SearchMode.AGENTIC,
            )
            result = await search_endpoint(request)

            mock_client.search.assert_called_once()


class TestExtractEndpoint:
    """Tests for POST /api/extract endpoint."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_extract_success(self):
        """GREEN: Successful extract request."""
        with patch("parallel_api.fastapi_app.get_parallel_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.extract = AsyncMock(return_value=MagicMock(
                extract_id="ext_test",
                results=[MagicMock(url="https://example.com", title="Page")],
                errors=[],
                model_dump=lambda: {
                    "extract_id": "ext_test",
                    "results": [{"url": "https://example.com"}],
                    "errors": [],
                },
            ))
            mock_get.return_value = mock_client

            from parallel_api.fastapi_app import extract_endpoint
            from parallel_api.models.extract import ExtractRequest

            request = ExtractRequest(urls=["https://example.com"])
            result = await extract_endpoint(request)

            assert result["extract_id"] == "ext_test"

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_extract_multiple_urls(self):
        """GREEN: Extract with multiple URLs."""
        with patch("parallel_api.fastapi_app.get_parallel_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.extract = AsyncMock(return_value=MagicMock(
                extract_id="ext_multi",
                results=[],
                errors=[],
                model_dump=lambda: {
                    "extract_id": "ext_multi",
                    "results": [],
                    "errors": [],
                },
            ))
            mock_get.return_value = mock_client

            from parallel_api.fastapi_app import extract_endpoint
            from parallel_api.models.extract import ExtractRequest

            request = ExtractRequest(
                urls=["https://a.com", "https://b.com", "https://c.com"]
            )
            result = await extract_endpoint(request)

            assert result["extract_id"] == "ext_multi"


class TestMonitorEndpoints:
    """Tests for /api/monitors endpoints."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_create_monitor(self):
        """GREEN: Create monitor endpoint."""
        with patch("parallel_api.fastapi_app.get_parallel_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.create_monitor = AsyncMock(return_value=MagicMock(
                monitor_id="mon_test",
                query="AI news",
                cadence=MagicMock(value="daily"),
                status=MagicMock(value="active"),
                model_dump=lambda: {
                    "monitor_id": "mon_test",
                    "query": "AI news",
                    "cadence": "daily",
                    "status": "active",
                },
            ))
            mock_get.return_value = mock_client

            from parallel_api.fastapi_app import create_monitor_endpoint
            from parallel_api.models.monitor import MonitorCreate

            request = MonitorCreate(query="AI news", cadence="daily")
            result = await create_monitor_endpoint(request)

            assert result["monitor_id"] == "mon_test"

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_list_monitors(self):
        """GREEN: List monitors endpoint."""
        with patch("parallel_api.fastapi_app.get_parallel_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.list_monitors = AsyncMock(return_value=[
                MagicMock(monitor_id="mon_1", model_dump=lambda: {"monitor_id": "mon_1"}),
                MagicMock(monitor_id="mon_2", model_dump=lambda: {"monitor_id": "mon_2"}),
            ])
            mock_get.return_value = mock_client

            from parallel_api.fastapi_app import list_monitors_endpoint

            result = await list_monitors_endpoint()

            assert len(result) == 2

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_delete_monitor(self):
        """GREEN: Delete monitor endpoint."""
        with patch("parallel_api.fastapi_app.get_parallel_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.delete_monitor = AsyncMock(return_value=None)
            mock_get.return_value = mock_client

            from parallel_api.fastapi_app import delete_monitor_endpoint

            # Should not raise
            await delete_monitor_endpoint("mon_123")
            mock_client.delete_monitor.assert_called_once_with("mon_123")


class TestTaskEndpoints:
    """Tests for /api/tasks endpoints."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_create_task_run(self):
        """GREEN: Create task run endpoint."""
        with patch("parallel_api.fastapi_app.get_parallel_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.create_task_run = AsyncMock(return_value=MagicMock(
                run_id="run_test",
                status=MagicMock(value="queued"),
                is_active=True,
                model_dump=lambda: {
                    "run_id": "run_test",
                    "status": "queued",
                    "is_active": True,
                },
            ))
            mock_get.return_value = mock_client

            from parallel_api.fastapi_app import create_task_endpoint
            from parallel_api.models.tasks import TaskRunCreate

            request = TaskRunCreate(processor="gpt-4", input="Test input")
            result = await create_task_endpoint(request)

            assert result["run_id"] == "run_test"

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_get_task_status(self):
        """GREEN: Get task status endpoint."""
        with patch("parallel_api.fastapi_app.get_parallel_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.get_task_run_status = AsyncMock(return_value=MagicMock(
                run_id="run_status",
                status=MagicMock(value="completed"),
                is_active=False,
                model_dump=lambda: {
                    "run_id": "run_status",
                    "status": "completed",
                    "is_active": False,
                },
            ))
            mock_get.return_value = mock_client

            from parallel_api.fastapi_app import get_task_status_endpoint

            result = await get_task_status_endpoint("run_status")

            assert result["status"] == "completed"


class TestFindAllEndpoints:
    """Tests for /api/findall endpoints."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_create_findall(self):
        """GREEN: Create findall endpoint."""
        with patch("parallel_api.fastapi_app.get_parallel_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.create_findall_run = AsyncMock(return_value=MagicMock(
                findall_id="fa_test",
                status=MagicMock(status=MagicMock(value="queued"), is_active=True),
                generator=MagicMock(value="core"),
                model_dump=lambda: {
                    "findall_id": "fa_test",
                    "status": {"status": "queued", "is_active": True},
                    "generator": "core",
                },
            ))
            mock_get.return_value = mock_client

            from parallel_api.fastapi_app import create_findall_endpoint
            from parallel_api.models.findall import FindAllCreate

            request = FindAllCreate(
                objective="Find tech companies",
                entity_type="company",
            )
            result = await create_findall_endpoint(request)

            assert result["findall_id"] == "fa_test"

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_get_findall_result(self):
        """GREEN: Get findall result endpoint."""
        with patch("parallel_api.fastapi_app.get_parallel_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.get_findall_result = AsyncMock(return_value=MagicMock(
                findall_id="fa_result",
                matches=[MagicMock(entity_id="ent_1", name="Company")],
                total_matches=1,
                model_dump=lambda: {
                    "findall_id": "fa_result",
                    "matches": [{"entity_id": "ent_1", "name": "Company"}],
                    "total_matches": 1,
                },
            ))
            mock_get.return_value = mock_client

            from parallel_api.fastapi_app import get_findall_result_endpoint

            result = await get_findall_result_endpoint("fa_result")

            assert result["total_matches"] == 1
