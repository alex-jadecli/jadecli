# ---
# entity_id: test-parallel-monitor-models
# entity_name: Monitor Model Tests
# entity_type_id: module
# entity_path: tests/parallel_api/models/test_monitor.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T19:00:00Z
# entity_exports: [TestMonitorCreate, TestMonitorResponse, TestMonitorCadence]
# entity_dependencies: [pytest, parallel_api.models.monitor]
# entity_callers: [pytest]
# entity_callees: [Monitor, MonitorCadence, MonitorStatus]
# entity_semver_impact: patch
# entity_test_coverage: parallel_api.models.monitor
# entity_tdd_cycle: red-green-refactor
# entity_actors: [dev, claude]
# entity_diagram: diagrams/parallel_api/monitor_sequence.md
# ---

"""
TDD Tests for Monitor Pydantic models.

Tests MonitorCreate, Monitor, MonitorCadence, MonitorStatus models.
"""

import pytest
from datetime import datetime
from uuid import uuid4


class TestMonitorCadence:
    """Tests for MonitorCadence enum."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_cadence_values(self):
        """GREEN: Verify all cadence values exist."""
        from parallel_api.models.monitor import MonitorCadence

        assert MonitorCadence.HOURLY.value == "hourly"
        assert MonitorCadence.DAILY.value == "daily"
        assert MonitorCadence.WEEKLY.value == "weekly"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_cadence_from_string(self):
        """GREEN: Create cadence from string."""
        from parallel_api.models.monitor import MonitorCadence

        cadence = MonitorCadence("daily")
        assert cadence == MonitorCadence.DAILY


class TestMonitorStatus:
    """Tests for MonitorStatus enum."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_status_values(self):
        """GREEN: Verify all status values exist."""
        from parallel_api.models.monitor import MonitorStatus

        assert MonitorStatus.ACTIVE.value == "active"
        assert MonitorStatus.PAUSED.value == "paused"
        assert MonitorStatus.DELETED.value == "deleted"


class TestMonitorCreate:
    """Tests for MonitorCreate request model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_minimal_monitor(self):
        """GREEN: Create monitor with required fields only."""
        from parallel_api.models.monitor import MonitorCreate

        monitor = MonitorCreate(
            query="AI news updates",
            cadence="daily",
        )

        assert monitor.query == "AI news updates"
        assert monitor.cadence == "daily"
        assert monitor.metadata is None
        assert monitor.webhook_url is None

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_monitor_with_webhook(self):
        """GREEN: Create monitor with webhook URL."""
        from parallel_api.models.monitor import MonitorCreate

        monitor = MonitorCreate(
            query="Tech news",
            cadence="hourly",
            webhook_url="https://example.com/webhook",
        )

        assert monitor.webhook_url == "https://example.com/webhook"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_monitor_with_metadata(self):
        """GREEN: Create monitor with metadata."""
        from parallel_api.models.monitor import MonitorCreate

        monitor = MonitorCreate(
            query="Stock updates",
            cadence="weekly",
            metadata={"category": "finance", "priority": "high"},
        )

        assert monitor.metadata == {"category": "finance", "priority": "high"}


class TestMonitorResponse:
    """Tests for Monitor response model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_monitor_response_fields(self):
        """GREEN: Monitor response has all expected fields."""
        from parallel_api.models.monitor import Monitor, MonitorCadence, MonitorStatus

        monitor = Monitor(
            monitor_id="mon_123",
            query="AI news",
            cadence=MonitorCadence.DAILY,
            status=MonitorStatus.ACTIVE,
            created_at=datetime.utcnow(),
        )

        assert monitor.monitor_id == "mon_123"
        assert monitor.query == "AI news"
        assert monitor.cadence == MonitorCadence.DAILY
        assert monitor.status == MonitorStatus.ACTIVE
        assert monitor.last_run_at is None

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_monitor_with_last_run(self):
        """GREEN: Monitor with last run timestamp."""
        from parallel_api.models.monitor import Monitor, MonitorCadence, MonitorStatus

        last_run = datetime.utcnow()
        monitor = Monitor(
            monitor_id="mon_456",
            query="Weather updates",
            cadence=MonitorCadence.HOURLY,
            status=MonitorStatus.ACTIVE,
            created_at=datetime.utcnow(),
            last_run_at=last_run,
        )

        assert monitor.last_run_at == last_run

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_monitor_serialization(self):
        """GREEN: Monitor serializes to dict."""
        from parallel_api.models.monitor import Monitor, MonitorCadence, MonitorStatus

        monitor = Monitor(
            monitor_id="mon_789",
            query="Test query",
            cadence=MonitorCadence.WEEKLY,
            status=MonitorStatus.PAUSED,
            created_at=datetime(2026, 1, 22, 12, 0, 0),
        )

        data = monitor.model_dump()
        assert data["monitor_id"] == "mon_789"
        assert data["cadence"] == MonitorCadence.WEEKLY
        assert data["status"] == MonitorStatus.PAUSED
