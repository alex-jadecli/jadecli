# ---
# entity_id: test-parallel-mcp
# entity_name: MCP Server Tests
# entity_type_id: module
# entity_path: tests/parallel_api/test_mcp_server.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T19:00:00Z
# entity_exports: [TestParallelSearchTool, TestParallelExtractTool, TestParallelMonitorTools, TestParallelTaskTools, TestParallelFindAllTools]
# entity_dependencies: [pytest, pytest_asyncio, parallel_api.mcp_server]
# entity_callers: [pytest]
# entity_callees: [mcp_server, mock_parallel_client]
# entity_semver_impact: patch
# entity_test_coverage: parallel_api.mcp_server
# entity_tdd_cycle: red-green-refactor
# entity_actors: [dev, claude]
# entity_diagram: diagrams/parallel_api/mcp_tools.md
# ---

"""
TDD Tests for FastMCP Server Tools.

Tests all MCP tools:
- parallel_search
- parallel_extract
- parallel_monitor_*
- parallel_task_*
- parallel_findall*

Each tool has its own test class.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch


class TestParallelSearchTool:
    """Tests for parallel_search MCP tool."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_search_basic(self):
        """GREEN: Search tool returns results."""
        with patch("parallel_api.mcp_server.get_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.search = AsyncMock(return_value=MagicMock(
                search_id="test-id",
                results=[
                    MagicMock(
                        url="https://example.com",
                        title="Test Result",
                        excerpts=["Excerpt text"],
                    )
                ],
            ))
            mock_get.return_value = mock_client

            from parallel_api.mcp_server import parallel_search

            result = await parallel_search(
                objective="Find AI companies",
                max_results=10,
                mode="one-shot",
            )

            assert "search_id" in result
            assert "results" in result
            assert result["result_count"] == 1

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_search_agentic_mode(self):
        """GREEN: Search with agentic mode."""
        with patch("parallel_api.mcp_server.get_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.search = AsyncMock(return_value=MagicMock(
                search_id="test-id",
                results=[],
            ))
            mock_get.return_value = mock_client

            from parallel_api.mcp_server import parallel_search

            result = await parallel_search(
                objective="Complex research query",
                max_results=50,
                mode="agentic",
            )

            mock_client.search.assert_called_once()
            call_args = mock_client.search.call_args
            assert call_args.kwargs["mode"] == "agentic"


class TestParallelExtractTool:
    """Tests for parallel_extract MCP tool."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_extract_basic(self):
        """GREEN: Extract tool returns content."""
        with patch("parallel_api.mcp_server.get_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.extract = AsyncMock(return_value=MagicMock(
                extract_id="ext-id",
                results=[
                    MagicMock(
                        url="https://example.com",
                        title="Test Page",
                        excerpts=["Extracted text"],
                        full_content=None,
                    )
                ],
                errors=[],
            ))
            mock_get.return_value = mock_client

            from parallel_api.mcp_server import parallel_extract

            result = await parallel_extract(
                urls=["https://example.com"],
                objective=None,
                include_full_content=False,
            )

            assert "extract_id" in result
            assert "results" in result
            assert "errors" in result

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_extract_with_objective(self):
        """GREEN: Extract with focus objective."""
        with patch("parallel_api.mcp_server.get_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.extract = AsyncMock(return_value=MagicMock(
                extract_id="ext-id",
                results=[],
                errors=[],
            ))
            mock_get.return_value = mock_client

            from parallel_api.mcp_server import parallel_extract

            result = await parallel_extract(
                urls=["https://example.com"],
                objective="Find pricing",
                include_full_content=False,
            )

            mock_client.extract.assert_called_once()


class TestParallelMonitorTools:
    """Tests for parallel_monitor_* MCP tools."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_monitor_create(self):
        """GREEN: Create monitor tool."""
        with patch("parallel_api.mcp_server.get_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.create_monitor = AsyncMock(return_value=MagicMock(
                monitor_id="mon-id",
                query="AI news",
                cadence=MagicMock(value="daily"),
                status=MagicMock(value="active"),
                created_at=MagicMock(isoformat=lambda: "2026-01-22T00:00:00Z"),
            ))
            mock_get.return_value = mock_client

            from parallel_api.mcp_server import parallel_monitor_create

            result = await parallel_monitor_create(
                query="AI news",
                cadence="daily",
            )

            assert result["monitor_id"] == "mon-id"
            assert result["query"] == "AI news"

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_monitor_list(self):
        """GREEN: List monitors tool."""
        with patch("parallel_api.mcp_server.get_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.list_monitors = AsyncMock(return_value=[
                MagicMock(
                    monitor_id="mon-1",
                    query="test",
                    cadence=MagicMock(value="daily"),
                    status=MagicMock(value="active"),
                    last_run_at=None,
                )
            ])
            mock_get.return_value = mock_client

            from parallel_api.mcp_server import parallel_monitor_list

            result = await parallel_monitor_list()

            assert "monitors" in result
            assert result["count"] == 1


class TestParallelTaskTools:
    """Tests for parallel_task_* MCP tools."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_task_run(self):
        """GREEN: Task run tool."""
        with patch("parallel_api.mcp_server.get_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.create_task_run = AsyncMock(return_value=MagicMock(
                run_id="run-id",
                status=MagicMock(value="completed"),
                is_active=False,
            ))
            mock_client.wait_for_task_run = AsyncMock(return_value=MagicMock(
                run_id="run-id",
                status=MagicMock(value="completed"),
                is_active=False,
            ))
            mock_client.get_task_run_result = AsyncMock(return_value={
                "output": "Task completed",
            })
            mock_get.return_value = mock_client

            from parallel_api.mcp_server import parallel_task_run

            result = await parallel_task_run(
                processor="gpt-4",
                input_text="Summarize this",
                wait_for_completion=True,
            )

            assert "run_id" in result


class TestParallelFindAllTools:
    """Tests for parallel_findall* MCP tools."""

    @pytest.mark.asyncio
    @pytest.mark.unit
    @pytest.mark.tdd_green
    async def test_findall_create(self):
        """GREEN: FindAll create tool."""
        with patch("parallel_api.mcp_server.get_client") as mock_get:
            mock_client = MagicMock()
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client.create_findall_run = AsyncMock(return_value=MagicMock(
                findall_id="fa-id",
                status=MagicMock(
                    status=MagicMock(value="queued"),
                    is_active=True,
                ),
                generator=MagicMock(value="core"),
            ))
            mock_get.return_value = mock_client

            from parallel_api.mcp_server import parallel_findall

            result = await parallel_findall(
                objective="Find tech companies",
                entity_type="company",
                match_limit=50,
                generator="core",
            )

            assert result["findall_id"] == "fa-id"
