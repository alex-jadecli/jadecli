"""Tests for jade.db — ORM models and database operations."""

import pytest
from jade.db.models import (
    Base,
)
from jade.db.repository import WorkflowRepository
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture
def db_session():
    """Create an in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    session = factory()
    yield session
    session.close()


class TestSchemaCreation:
    def test_all_tables_created(self, db_session):
        tables = Base.metadata.tables.keys()
        expected = {
            "workflows",
            "workflow_runs",
            "tasks",
            "task_instances",
            "task_logs",
            "config_store",
        }
        assert expected == set(tables)


class TestWorkflowRepository:
    def test_create_workflow(self, db_session):
        repo = WorkflowRepository(db_session)
        wf = repo.create_workflow(name="test_flow", description="A test")
        assert wf.id is not None
        assert wf.name == "test_flow"

    def test_get_workflow(self, db_session):
        repo = WorkflowRepository(db_session)
        repo.create_workflow(name="findme")
        db_session.commit()

        found = repo.get_workflow("findme")
        assert found is not None
        assert found.name == "findme"

    def test_get_nonexistent(self, db_session):
        repo = WorkflowRepository(db_session)
        assert repo.get_workflow("ghost") is None

    def test_list_workflows(self, db_session):
        repo = WorkflowRepository(db_session)
        repo.create_workflow(name="flow_a")
        repo.create_workflow(name="flow_b")
        db_session.commit()

        flows = repo.list_workflows()
        names = [f.name for f in flows]
        assert "flow_a" in names
        assert "flow_b" in names

    def test_create_and_list_runs(self, db_session):
        repo = WorkflowRepository(db_session)
        wf = repo.create_workflow(name="runnable")
        db_session.commit()

        run = repo.create_run(workflow_id=wf.id)
        db_session.commit()

        assert run.id is not None
        assert run.state == "pending"

        runs = repo.list_runs("runnable")
        assert len(runs) == 1

    def test_update_run_state(self, db_session):
        repo = WorkflowRepository(db_session)
        wf = repo.create_workflow(name="stateful")
        db_session.commit()

        run = repo.create_run(workflow_id=wf.id)
        db_session.commit()

        repo.update_run_state(run.id, "success")
        db_session.commit()

        updated = repo.get_run(run.id)
        assert updated.state == "success"

    def test_create_task(self, db_session):
        repo = WorkflowRepository(db_session)
        wf = repo.create_workflow(name="with_tasks")
        db_session.commit()

        t = repo.create_task(workflow_id=wf.id, name="extract", depends_on=[], retry_count=2)
        db_session.commit()

        assert t.id is not None
        assert t.name == "extract"
        assert t.retry_count == 2

    def test_config_store(self, db_session):
        repo = WorkflowRepository(db_session)

        repo.set_config("api_key", "secret123")
        db_session.commit()

        assert repo.get_config("api_key") == "secret123"

        # Update
        repo.set_config("api_key", "new_secret")
        db_session.commit()

        assert repo.get_config("api_key") == "new_secret"

    def test_get_missing_config(self, db_session):
        repo = WorkflowRepository(db_session)
        assert repo.get_config("nonexistent") is None

    def test_task_logs(self, db_session):
        repo = WorkflowRepository(db_session)
        wf = repo.create_workflow(name="logged")
        db_session.commit()

        t = repo.create_task(workflow_id=wf.id, name="step1")
        run = repo.create_run(workflow_id=wf.id)
        db_session.commit()

        ti = repo.create_task_instance(run_id=run.id, task_id=t.id)
        db_session.commit()

        repo.add_log(ti.id, "Starting task", level="INFO")
        repo.add_log(ti.id, "Task completed", level="INFO")
        db_session.commit()

        logs = repo.get_logs(ti.id)
        assert len(logs) == 2
        assert logs[0].message == "Starting task"
