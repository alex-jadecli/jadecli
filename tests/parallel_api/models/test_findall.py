# ---
# entity_id: test-parallel-findall-models
# entity_name: FindAll Model Tests
# entity_type_id: module
# entity_path: tests/parallel_api/models/test_findall.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T19:00:00Z
# entity_exports: [TestFindAllCreate, TestFindAllRun, TestFindAllStatus, TestFindAllGenerator]
# entity_dependencies: [pytest, parallel_api.models.findall]
# entity_callers: [pytest]
# entity_callees: [FindAllCreate, FindAllRun, FindAllStatus, FindAllGenerator]
# entity_semver_impact: patch
# entity_test_coverage: parallel_api.models.findall
# entity_tdd_cycle: red-green-refactor
# entity_actors: [dev, claude]
# entity_diagram: diagrams/parallel_api/findall_sequence.md
# ---

"""
TDD Tests for FindAll Pydantic models.

Tests FindAllCreate, FindAllRun, FindAllStatus, FindAllGenerator,
MatchCondition, FindAllResult models.
"""

import pytest
from datetime import datetime


class TestFindAllGenerator:
    """Tests for FindAllGenerator enum."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_generator_values(self):
        """GREEN: Verify all generator values exist."""
        from parallel_api.models.findall import FindAllGenerator

        assert FindAllGenerator.CORE.value == "core"
        assert FindAllGenerator.ADVANCED.value == "advanced"


class TestFindAllStatus:
    """Tests for FindAllStatus enum."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_status_values(self):
        """GREEN: Verify all findall status values exist."""
        from parallel_api.models.findall import FindAllStatus

        assert FindAllStatus.QUEUED.value == "queued"
        assert FindAllStatus.RUNNING.value == "running"
        assert FindAllStatus.COMPLETED.value == "completed"
        assert FindAllStatus.FAILED.value == "failed"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_is_active_property(self):
        """GREEN: Active status detection."""
        from parallel_api.models.findall import FindAllStatusInfo

        active_info = FindAllStatusInfo(
            status="queued",
            is_active=True,
        )
        assert active_info.is_active is True

        completed_info = FindAllStatusInfo(
            status="completed",
            is_active=False,
        )
        assert completed_info.is_active is False


class TestMatchCondition:
    """Tests for MatchCondition model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_match_condition_basic(self):
        """GREEN: Create basic match condition."""
        from parallel_api.models.findall import MatchCondition

        condition = MatchCondition(
            field="industry",
            operator="equals",
            value="technology",
        )

        assert condition.field == "industry"
        assert condition.operator == "equals"
        assert condition.value == "technology"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_match_condition_contains(self):
        """GREEN: Create contains match condition."""
        from parallel_api.models.findall import MatchCondition

        condition = MatchCondition(
            field="description",
            operator="contains",
            value="AI",
        )

        assert condition.operator == "contains"


class TestFindAllCreate:
    """Tests for FindAllCreate request model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_minimal_findall(self):
        """GREEN: Create findall with required fields only."""
        from parallel_api.models.findall import FindAllCreate

        findall = FindAllCreate(
            objective="Find AI startups in San Francisco",
            entity_type="company",
        )

        assert findall.objective == "Find AI startups in San Francisco"
        assert findall.entity_type == "company"
        assert findall.generator == "core"  # Default
        assert findall.match_limit == 100  # Default

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_findall_with_conditions(self):
        """GREEN: Create findall with match conditions."""
        from parallel_api.models.findall import FindAllCreate, MatchCondition

        findall = FindAllCreate(
            objective="Find tech companies",
            entity_type="company",
            match_conditions=[
                MatchCondition(field="industry", operator="equals", value="technology"),
                MatchCondition(field="employees", operator="greater_than", value="100"),
            ],
        )

        assert len(findall.match_conditions) == 2
        assert findall.match_conditions[0].field == "industry"

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_create_findall_advanced_generator(self):
        """GREEN: Create findall with advanced generator."""
        from parallel_api.models.findall import FindAllCreate

        findall = FindAllCreate(
            objective="Complex entity search",
            entity_type="person",
            generator="advanced",
            match_limit=50,
        )

        assert findall.generator == "advanced"
        assert findall.match_limit == 50


class TestFindAllRun:
    """Tests for FindAllRun response model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_findall_run_queued(self):
        """GREEN: FindAll run in queued state."""
        from parallel_api.models.findall import (
            FindAllRun,
            FindAllStatusInfo,
            FindAllGenerator,
        )

        run = FindAllRun(
            findall_id="fa_123",
            status=FindAllStatusInfo(status="queued", is_active=True),
            generator=FindAllGenerator.CORE,
            created_at=datetime.utcnow(),
        )

        assert run.findall_id == "fa_123"
        assert run.status.is_active is True
        assert run.generator == FindAllGenerator.CORE

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_findall_run_completed(self):
        """GREEN: FindAll run in completed state."""
        from parallel_api.models.findall import (
            FindAllRun,
            FindAllStatusInfo,
            FindAllGenerator,
        )

        run = FindAllRun(
            findall_id="fa_456",
            status=FindAllStatusInfo(status="completed", is_active=False),
            generator=FindAllGenerator.ADVANCED,
            created_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
        )

        assert run.status.is_active is False
        assert run.completed_at is not None


class TestFindAllResult:
    """Tests for FindAllResult model."""

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_findall_result_with_matches(self):
        """GREEN: FindAll result with entity matches."""
        from parallel_api.models.findall import FindAllResult, EntityMatch

        result = FindAllResult(
            findall_id="fa_result",
            matches=[
                EntityMatch(
                    entity_id="ent_1",
                    entity_type="company",
                    name="TechCorp",
                    confidence=0.95,
                    data={"industry": "technology", "location": "SF"},
                ),
                EntityMatch(
                    entity_id="ent_2",
                    entity_type="company",
                    name="AIStartup",
                    confidence=0.87,
                    data={"industry": "AI", "location": "NYC"},
                ),
            ],
            total_matches=2,
        )

        assert result.findall_id == "fa_result"
        assert len(result.matches) == 2
        assert result.matches[0].name == "TechCorp"
        assert result.matches[0].confidence == 0.95
        assert result.total_matches == 2

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_findall_result_empty(self):
        """GREEN: FindAll result with no matches."""
        from parallel_api.models.findall import FindAllResult

        result = FindAllResult(
            findall_id="fa_empty",
            matches=[],
            total_matches=0,
        )

        assert len(result.matches) == 0
        assert result.total_matches == 0

    @pytest.mark.unit
    @pytest.mark.tdd_green
    def test_entity_match_serialization(self):
        """GREEN: Entity match serializes to dict."""
        from parallel_api.models.findall import EntityMatch

        match = EntityMatch(
            entity_id="ent_serial",
            entity_type="person",
            name="John Doe",
            confidence=0.92,
            data={"role": "CEO"},
        )

        data = match.model_dump()
        assert data["entity_id"] == "ent_serial"
        assert data["confidence"] == 0.92
