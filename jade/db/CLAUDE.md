# jade/db — Database Layer

## Files
- models.py — SQLAlchemy ORM models (workflows, workflow_runs, tasks, task_instances, task_logs, config_store)
- engine.py — Database engine setup, session factory
- repository.py — Data access layer (CRUD operations)

## Interfaces
- `get_engine(db_url)` — Returns SQLAlchemy engine
- `get_session()` — Returns session context manager
- `WorkflowRepository` — CRUD for workflows and runs

## Boundaries
- MUST NOT import from jade.cli or jade.core
- MUST use SQLAlchemy ORM exclusively (no raw SQL)
- All queries go through repository.py, not direct model access
