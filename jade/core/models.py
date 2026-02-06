"""Core data models for JadeFlow workflow orchestration."""

from __future__ import annotations

import enum
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


class TaskState(enum.Enum):
    """Lifecycle states for a task instance."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    UPSTREAM_FAILED = "upstream_failed"


class FlowState(enum.Enum):
    """Lifecycle states for a workflow run."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


class TriggerType(enum.Enum):
    """How a workflow run was triggered."""

    MANUAL = "manual"
    SCHEDULE = "schedule"
    API = "api"


@dataclass
class RetryPolicy:
    """Configurable retry behavior for tasks."""

    max_retries: int = 0
    delay_seconds: float = 1.0
    backoff_factor: float = 2.0


@dataclass
class TaskSpec:
    """Specification for a task within a flow.

    Created by the @task decorator. Holds the callable and metadata
    but does NOT hold runtime state (that's TaskInstance).
    """

    name: str
    func: Any  # The decorated callable
    retries: RetryPolicy = field(default_factory=RetryPolicy)
    timeout_seconds: float | None = None
    depends_on: list[str] = field(default_factory=list)
    task_id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])

    def __hash__(self) -> int:
        return hash(self.name)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, TaskSpec):
            return NotImplemented
        return self.name == other.name


@dataclass
class TaskResult:
    """Result of executing a single task instance."""

    task_name: str
    state: TaskState
    result: Any = None
    error: str | None = None
    attempt: int = 1
    started_at: datetime | None = None
    ended_at: datetime | None = None


@dataclass
class FlowSpec:
    """Specification for a workflow (DAG of tasks).

    Created by the @flow decorator.
    """

    name: str
    func: Any  # The decorated callable that defines the DAG
    schedule: str | None = None  # Cron expression
    description: str = ""
    flow_id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])


@dataclass
class FlowRun:
    """Runtime state for a single execution of a flow."""

    flow_name: str
    run_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    state: FlowState = FlowState.PENDING
    trigger: TriggerType = TriggerType.MANUAL
    params: dict[str, Any] = field(default_factory=dict)
    task_results: dict[str, TaskResult] = field(default_factory=dict)
    started_at: datetime | None = None
    ended_at: datetime | None = None
