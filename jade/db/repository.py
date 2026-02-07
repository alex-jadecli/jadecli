"""Data access layer for JadeFlow persistence."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from jade.db.models import ConfigStore, Task, TaskInstance, TaskLog, Workflow, WorkflowRun


class WorkflowRepository:
    """CRUD operations for workflows and their runs."""

    def __init__(self, session: Session) -> None:
        self.session = session

    # -- Workflows --

    def create_workflow(
        self,
        name: str,
        description: str = "",
        file_path: str | None = None,
        schedule: str | None = None,
        tags: dict | None = None,
    ) -> Workflow:
        wf = Workflow(
            name=name,
            description=description,
            file_path=file_path,
            schedule=schedule,
            tags=tags,
        )
        self.session.add(wf)
        self.session.flush()
        return wf

    def get_workflow(self, name: str) -> Workflow | None:
        return self.session.query(Workflow).filter_by(name=name).first()

    def list_workflows(self) -> list[Workflow]:
        return self.session.query(Workflow).order_by(Workflow.created_at.desc()).all()

    # -- Workflow Runs --

    def create_run(
        self,
        workflow_id: int,
        trigger_type: str = "manual",
        params: dict | None = None,
    ) -> WorkflowRun:
        run = WorkflowRun(
            workflow_id=workflow_id,
            trigger_type=trigger_type,
            params=params,
            started_at=datetime.now(tz=UTC),
        )
        self.session.add(run)
        self.session.flush()
        return run

    def get_run(self, run_id: int) -> WorkflowRun | None:
        return self.session.get(WorkflowRun, run_id)

    def list_runs(self, workflow_name: str | None = None) -> list[WorkflowRun]:
        query = self.session.query(WorkflowRun)
        if workflow_name:
            query = query.join(Workflow).filter(Workflow.name == workflow_name)
        return query.order_by(WorkflowRun.started_at.desc()).all()

    def update_run_state(self, run_id: int, state: str, ended_at: datetime | None = None) -> None:
        run = self.session.get(WorkflowRun, run_id)
        if run:
            run.state = state
            if ended_at:
                run.ended_at = ended_at
            self.session.flush()

    # -- Tasks --

    def create_task(
        self,
        workflow_id: int,
        name: str,
        task_type: str = "python",
        depends_on: list[str] | None = None,
        retry_count: int = 0,
        timeout: int | None = None,
    ) -> Task:
        t = Task(
            workflow_id=workflow_id,
            name=name,
            task_type=task_type,
            depends_on=depends_on,
            retry_count=retry_count,
            timeout=timeout,
        )
        self.session.add(t)
        self.session.flush()
        return t

    # -- Task Instances --

    def create_task_instance(
        self, run_id: int, task_id: int, state: str = "pending"
    ) -> TaskInstance:
        ti = TaskInstance(run_id=run_id, task_id=task_id, state=state)
        self.session.add(ti)
        self.session.flush()
        return ti

    def update_task_instance(
        self,
        instance_id: int,
        state: str,
        error_message: str | None = None,
        result: dict | None = None,
    ) -> None:
        ti = self.session.get(TaskInstance, instance_id)
        if ti:
            ti.state = state
            if state == "running":
                ti.started_at = datetime.now(tz=UTC)
            if state in ("success", "failed", "skipped", "upstream_failed"):
                ti.ended_at = datetime.now(tz=UTC)
            if error_message:
                ti.error_message = error_message
            if result is not None:
                ti.result = result
            self.session.flush()

    # -- Task Logs --

    def add_log(self, task_instance_id: int, message: str, level: str = "INFO") -> TaskLog:
        log = TaskLog(task_instance_id=task_instance_id, level=level, message=message)
        self.session.add(log)
        self.session.flush()
        return log

    def get_logs(self, task_instance_id: int) -> list[TaskLog]:
        return (
            self.session.query(TaskLog)
            .filter_by(task_instance_id=task_instance_id)
            .order_by(TaskLog.timestamp)
            .all()
        )

    # -- Config Store --

    def set_config(self, key: str, value: str) -> None:
        existing = self.session.get(ConfigStore, key)
        if existing:
            existing.value = value
            existing.updated_at = datetime.now(tz=UTC)
        else:
            self.session.add(ConfigStore(key=key, value=value))
        self.session.flush()

    def get_config(self, key: str) -> str | None:
        entry = self.session.get(ConfigStore, key)
        return entry.value if entry else None
