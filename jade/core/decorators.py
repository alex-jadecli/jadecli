"""Decorators for defining JadeFlow tasks and flows."""

from __future__ import annotations

import functools
from typing import Any

from jade.core.dag import DAG
from jade.core.models import FlowSpec, RetryPolicy, TaskSpec

# Module-level registry of all defined flows
_flow_registry: dict[str, FlowSpec] = {}


def task(
    name: str | None = None,
    *,
    retries: int = 0,
    retry_delay: float = 1.0,
    retry_backoff: float = 2.0,
    timeout: float | None = None,
    depends_on: list[str] | None = None,
) -> Any:
    """Decorator to define a JadeFlow task.

    Usage:
        @task(name="extract")
        def extract_data():
            return {"rows": 100}

        @task(name="transform", depends_on=["extract"])
        def transform_data(extract_result):
            return {"processed": extract_result["rows"]}
    """

    def decorator(func: Any) -> TaskSpec:
        task_name = name or func.__name__
        spec = TaskSpec(
            name=task_name,
            func=func,
            retries=RetryPolicy(
                max_retries=retries,
                delay_seconds=retry_delay,
                backoff_factor=retry_backoff,
            ),
            timeout_seconds=timeout,
            depends_on=depends_on or [],
        )
        functools.update_wrapper(spec, func)
        return spec

    return decorator


def flow(
    name: str | None = None,
    *,
    schedule: str | None = None,
    description: str = "",
) -> Any:
    """Decorator to define a JadeFlow workflow.

    The decorated function should return a list of TaskSpec objects
    that form the DAG.

    Usage:
        @flow(name="etl_pipeline", schedule="0 * * * *")
        def my_pipeline():
            return [extract_task, transform_task, load_task]
    """

    def decorator(func: Any) -> FlowSpec:
        flow_name = name or func.__name__
        spec = FlowSpec(
            name=flow_name,
            func=func,
            schedule=schedule,
            description=description,
        )
        _flow_registry[flow_name] = spec
        functools.update_wrapper(spec, func)
        return spec

    return decorator


def get_flow(name: str) -> FlowSpec | None:
    """Look up a registered flow by name."""
    return _flow_registry.get(name)


def list_flows() -> list[FlowSpec]:
    """Return all registered flows."""
    return list(_flow_registry.values())


def clear_registry() -> None:
    """Clear the flow registry (useful for testing)."""
    _flow_registry.clear()


def build_dag(flow_spec: FlowSpec) -> DAG:
    """Build a DAG from a flow spec by calling its definition function."""
    tasks = flow_spec.func()
    if not isinstance(tasks, list):
        msg = f"Flow '{flow_spec.name}' must return a list of TaskSpec objects"
        raise TypeError(msg)

    dag = DAG()
    for t in tasks:
        if not isinstance(t, TaskSpec):
            msg = f"Flow '{flow_spec.name}' returned non-TaskSpec: {type(t)}"
            raise TypeError(msg)
        dag.add_task(t)

    return dag
