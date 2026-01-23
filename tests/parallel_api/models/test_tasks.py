# ---
# entity_id: test-parallel-tasks-models
# entity_name: Tasks Model Tests
# entity_type_id: module
# entity_path: tests/parallel_api/models/test_tasks.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T19:00:00Z
# entity_exports: [TestTaskRunCreate, TestTaskRun, TestTaskRunStatus]
# entity_dependencies: [pytest, parallel_api.models.tasks]
# entity_callers: [pytest]
# entity_callees: [TaskRunCreate, TaskRun, TaskRunStatus]
# entity_semver_impact: patch
# entity_test_coverage: parallel_api.models.tasks
# entity_tdd_cycle: red-green-refactor
# entity_actors: [dev, claude]
# entity_diagram: diagrams/parallel_api/tasks_sequence.md
# ---

"""
TDD Tests for Tasks Pydantic models.

Tests TaskRunCreate, TaskRun, TaskRunStatus models.
"""

import pytest
from datetime import datetime


class TestTaskRunStatus:
    """Tests for TaskRunStatus enum."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_status_values(self):
        """GREEN: Verify all task status values exist."""
        from parallel_api.models.tasks import TaskRunStatus

        assert TaskRunStatus.QUEUED.value == "queued"
        assert TaskRunStatus.RUNNING.value == "running"
        assert TaskRunStatus.COMPLETED.value == "completed"
        assert TaskRunStatus.FAILED.value == "failed"
        assert TaskRunStatus.CANCELLED.value == "cancelled"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_active_statuses(self):
        """GREEN: Queued and running are active statuses."""
        from parallel_api.models.tasks import TaskRunStatus

        active_statuses = [TaskRunStatus.QUEUED, TaskRunStatus.RUNNING]
        terminal_statuses = [
            TaskRunStatus.COMPLETED,
            TaskRunStatus.FAILED,
            TaskRunStatus.CANCELLED,
        ]

        for status in active_statuses:
            assert status.value in ["queued", "running"]

        for status in terminal_statuses:
            assert status.value in ["completed", "failed", "cancelled"]


class TestTaskRunCreate:
    """Tests for TaskRunCreate request model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_minimal_task(self):
        """GREEN: Create task with required fields only."""
        from parallel_api.models.tasks import TaskRunCreate

        task = TaskRunCreate(
            processor="gpt-4",
            input="Summarize this document",
        )

        assert task.processor == "gpt-4"
        assert task.input == "Summarize this document"
        assert task.metadata is None
        assert task.enable_events is True  # Default

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_task_with_metadata(self):
        """GREEN: Create task with metadata."""
        from parallel_api.models.tasks import TaskRunCreate

        task = TaskRunCreate(
            processor="claude-3",
            input="Analyze this code",
            metadata={"project": "jadecli", "type": "code-review"},
        )

        assert task.metadata == {"project": "jadecli", "type": "code-review"}

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_task_disable_events(self):
        """GREEN: Create task with events disabled."""
        from parallel_api.models.tasks import TaskRunCreate

        task = TaskRunCreate(
            processor="llama-3",
            input="Quick task",
            enable_events=False,
        )

        assert task.enable_events is False


class TestTaskRun:
    """Tests for TaskRun response model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_task_run_queued(self):
        """GREEN: Task run in queued state."""
        from parallel_api.models.tasks import TaskRun, TaskRunStatus

        task = TaskRun(
            run_id="run_abc123",
            status=TaskRunStatus.QUEUED,
            is_active=True,
            created_at=datetime.utcnow(),
        )

        assert task.run_id == "run_abc123"
        assert task.status == TaskRunStatus.QUEUED
        assert task.is_active is True

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_task_run_completed(self):
        """GREEN: Task run in completed state."""
        from parallel_api.models.tasks import TaskRun, TaskRunStatus

        task = TaskRun(
            run_id="run_xyz789",
            status=TaskRunStatus.COMPLETED,
            is_active=False,
            created_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
        )

        assert task.status == TaskRunStatus.COMPLETED
        assert task.is_active is False
        assert task.completed_at is not None

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_task_run_failed(self):
        """GREEN: Task run in failed state with error."""
        from parallel_api.models.tasks import TaskRun, TaskRunStatus

        task = TaskRun(
            run_id="run_err456",
            status=TaskRunStatus.FAILED,
            is_active=False,
            created_at=datetime.utcnow(),
            error="Rate limit exceeded",
        )

        assert task.status == TaskRunStatus.FAILED
        assert task.error == "Rate limit exceeded"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_task_run_serialization(self):
        """GREEN: Task run serializes to dict."""
        from parallel_api.models.tasks import TaskRun, TaskRunStatus

        task = TaskRun(
            run_id="run_serial",
            status=TaskRunStatus.RUNNING,
            is_active=True,
            created_at=datetime(2026, 1, 22, 12, 0, 0),
        )

        data = task.model_dump()
        assert data["run_id"] == "run_serial"
        assert data["is_active"] is True


class TestTaskRunResult:
    """Tests for TaskRunResult model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_task_result_output(self):
        """GREEN: Task result with output."""
        from parallel_api.models.tasks import TaskRunResult

        result = TaskRunResult(
            run_id="run_result",
            output="The document summary is...",
        )

        assert result.run_id == "run_result"
        assert result.output == "The document summary is..."

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_task_result_with_usage(self):
        """GREEN: Task result with usage metrics."""
        from parallel_api.models.tasks import TaskRunResult

        result = TaskRunResult(
            run_id="run_usage",
            output="Result text",
            usage={"tokens_in": 100, "tokens_out": 50},
        )

        assert result.usage == {"tokens_in": 100, "tokens_out": 50}
