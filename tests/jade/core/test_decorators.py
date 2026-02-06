"""Tests for jade.core.decorators — @flow and @task."""

import pytest
from jade.core.decorators import (
    build_dag,
    clear_registry,
    flow,
    get_flow,
    list_flows,
    task,
)
from jade.core.models import FlowSpec, TaskSpec


@pytest.fixture(autouse=True)
def _clean_registry():
    """Clear the flow registry before each test."""
    clear_registry()
    yield
    clear_registry()


class TestTaskDecorator:
    def test_basic_task(self):
        @task(name="my_task")
        def do_work():
            return 42

        assert isinstance(do_work, TaskSpec)
        assert do_work.name == "my_task"
        assert do_work.func() == 42

    def test_task_uses_func_name(self):
        @task()
        def extract_data():
            pass

        assert extract_data.name == "extract_data"

    def test_task_with_dependencies(self):
        @task(name="child", depends_on=["parent"])
        def child_task():
            pass

        assert child_task.depends_on == ["parent"]

    def test_task_with_retries(self):
        @task(name="flaky", retries=3, retry_delay=2.0, retry_backoff=1.5)
        def flaky_task():
            pass

        assert flaky_task.retries.max_retries == 3
        assert flaky_task.retries.delay_seconds == 2.0
        assert flaky_task.retries.backoff_factor == 1.5

    def test_task_with_timeout(self):
        @task(name="slow", timeout=30.0)
        def slow_task():
            pass

        assert slow_task.timeout_seconds == 30.0


class TestFlowDecorator:
    def test_basic_flow(self):
        @task(name="a")
        def a():
            pass

        @flow(name="my_flow")
        def my_flow():
            return [a]

        assert isinstance(my_flow, FlowSpec)
        assert my_flow.name == "my_flow"

    def test_flow_registered(self):
        @task(name="a")
        def a():
            pass

        @flow(name="registered_flow")
        def registered():
            return [a]

        result = get_flow("registered_flow")
        assert result is not None
        assert result.name == "registered_flow"

    def test_flow_with_schedule(self):
        @flow(name="scheduled", schedule="0 * * * *")
        def scheduled():
            return []

        assert scheduled.schedule == "0 * * * *"

    def test_list_flows(self):
        @flow(name="flow_a")
        def a():
            return []

        @flow(name="flow_b")
        def b():
            return []

        flows = list_flows()
        names = [f.name for f in flows]
        assert "flow_a" in names
        assert "flow_b" in names

    def test_get_nonexistent_flow(self):
        assert get_flow("does_not_exist") is None


class TestBuildDag:
    def test_build_from_flow(self):
        @task(name="step1")
        def step1():
            pass

        @task(name="step2", depends_on=["step1"])
        def step2():
            pass

        @flow(name="test_flow")
        def test_flow():
            return [step1, step2]

        dag = build_dag(test_flow)
        assert dag.task_count == 2
        order = dag.resolve()
        assert order[0].name == "step1"
        assert order[1].name == "step2"

    def test_build_rejects_non_list(self):
        @flow(name="bad_flow")
        def bad():
            return "not a list"

        with pytest.raises(TypeError, match="must return a list"):
            build_dag(bad)

    def test_build_rejects_non_taskspec(self):
        @flow(name="bad_flow2")
        def bad2():
            return ["not", "tasks"]

        with pytest.raises(TypeError, match="non-TaskSpec"):
            build_dag(bad2)
