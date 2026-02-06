"""Task executors for JadeFlow workflows."""

from __future__ import annotations

import logging
import time
from datetime import UTC, datetime

from jade.core.dag import DAG
from jade.core.models import FlowRun, FlowState, TaskResult, TaskSpec, TaskState
from jade.core.state import transition_flow

logger = logging.getLogger(__name__)


class SequentialExecutor:
    """Executes DAG tasks sequentially in topological order.

    Handles retries, timeouts, and upstream failure propagation.
    """

    def run(self, dag: DAG, flow_run: FlowRun) -> FlowRun:
        """Execute all tasks in the DAG sequentially.

        Returns the updated FlowRun with all task results.
        """
        flow_run.state = transition_flow(flow_run.state, FlowState.RUNNING)
        flow_run.started_at = datetime.now(tz=UTC)

        execution_order = dag.resolve()
        failed_tasks: set[str] = set()

        for task_spec in execution_order:
            # Check if any upstream task failed
            upstream_failed = any(dep in failed_tasks for dep in task_spec.depends_on)

            if upstream_failed:
                result = TaskResult(
                    task_name=task_spec.name,
                    state=TaskState.UPSTREAM_FAILED,
                    started_at=datetime.now(tz=UTC),
                    ended_at=datetime.now(tz=UTC),
                )
                failed_tasks.add(task_spec.name)
                flow_run.task_results[task_spec.name] = result
                logger.info("Task '%s' skipped: upstream failure", task_spec.name)
                continue

            result = self._execute_task(task_spec, flow_run)
            flow_run.task_results[task_spec.name] = result

            if result.state == TaskState.FAILED:
                failed_tasks.add(task_spec.name)

        # Determine flow outcome
        if failed_tasks:
            flow_run.state = transition_flow(flow_run.state, FlowState.FAILED)
        else:
            flow_run.state = transition_flow(flow_run.state, FlowState.SUCCESS)

        flow_run.ended_at = datetime.now(tz=UTC)
        return flow_run

    def _execute_task(self, task_spec: TaskSpec, flow_run: FlowRun) -> TaskResult:
        """Execute a single task with retry logic."""
        max_attempts = task_spec.retries.max_retries + 1
        delay = task_spec.retries.delay_seconds
        last_error: str | None = None
        started = datetime.now(tz=UTC)

        for attempt in range(1, max_attempts + 1):
            started = datetime.now(tz=UTC)
            logger.info(
                "Task '%s' attempt %d/%d started",
                task_spec.name,
                attempt,
                max_attempts,
            )

            try:
                # Collect results from dependencies to pass as context
                dep_results = {}
                for dep_name in task_spec.depends_on:
                    if dep_name in flow_run.task_results:
                        dep_results[dep_name] = flow_run.task_results[dep_name].result

                # Execute the task function
                value = task_spec.func(dep_results) if dep_results else task_spec.func()

                ended = datetime.now(tz=UTC)
                logger.info("Task '%s' succeeded", task_spec.name)
                return TaskResult(
                    task_name=task_spec.name,
                    state=TaskState.SUCCESS,
                    result=value,
                    attempt=attempt,
                    started_at=started,
                    ended_at=ended,
                )
            except Exception as exc:
                last_error = str(exc)
                logger.warning(
                    "Task '%s' attempt %d failed: %s",
                    task_spec.name,
                    attempt,
                    last_error,
                )

                if attempt < max_attempts:
                    time.sleep(delay)
                    delay *= task_spec.retries.backoff_factor

        return TaskResult(
            task_name=task_spec.name,
            state=TaskState.FAILED,
            error=last_error,
            attempt=max_attempts,
            started_at=started,
            ended_at=datetime.now(tz=UTC),
        )
