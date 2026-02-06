"""Tests for jade.core.models."""

from jade.core.models import (
    FlowRun,
    FlowState,
    RetryPolicy,
    TaskResult,
    TaskSpec,
    TaskState,
    TriggerType,
)


class TestTaskState:
    def test_all_states_exist(self):
        assert TaskState.PENDING.value == "pending"
        assert TaskState.RUNNING.value == "running"
        assert TaskState.SUCCESS.value == "success"
        assert TaskState.FAILED.value == "failed"
        assert TaskState.SKIPPED.value == "skipped"
        assert TaskState.UPSTREAM_FAILED.value == "upstream_failed"


class TestFlowState:
    def test_all_states_exist(self):
        assert FlowState.PENDING.value == "pending"
        assert FlowState.RUNNING.value == "running"
        assert FlowState.SUCCESS.value == "success"
        assert FlowState.FAILED.value == "failed"


class TestRetryPolicy:
    def test_defaults(self):
        policy = RetryPolicy()
        assert policy.max_retries == 0
        assert policy.delay_seconds == 1.0
        assert policy.backoff_factor == 2.0

    def test_custom_values(self):
        policy = RetryPolicy(max_retries=3, delay_seconds=5.0, backoff_factor=1.5)
        assert policy.max_retries == 3
        assert policy.delay_seconds == 5.0
        assert policy.backoff_factor == 1.5


class TestTaskSpec:
    def test_creation(self):
        spec = TaskSpec(name="test_task", func=lambda: None)
        assert spec.name == "test_task"
        assert spec.depends_on == []
        assert spec.retries.max_retries == 0
        assert spec.timeout_seconds is None

    def test_equality(self):
        spec1 = TaskSpec(name="task_a", func=lambda: None)
        spec2 = TaskSpec(name="task_a", func=lambda: None)
        assert spec1 == spec2

    def test_inequality(self):
        spec1 = TaskSpec(name="task_a", func=lambda: None)
        spec2 = TaskSpec(name="task_b", func=lambda: None)
        assert spec1 != spec2

    def test_hash(self):
        spec1 = TaskSpec(name="task_a", func=lambda: None)
        spec2 = TaskSpec(name="task_a", func=lambda: None)
        assert hash(spec1) == hash(spec2)

    def test_with_dependencies(self):
        spec = TaskSpec(name="child", func=lambda: None, depends_on=["parent"])
        assert spec.depends_on == ["parent"]


class TestTaskResult:
    def test_success_result(self):
        result = TaskResult(task_name="test", state=TaskState.SUCCESS, result={"data": 42})
        assert result.state == TaskState.SUCCESS
        assert result.result == {"data": 42}
        assert result.error is None

    def test_failed_result(self):
        result = TaskResult(task_name="test", state=TaskState.FAILED, error="something broke")
        assert result.state == TaskState.FAILED
        assert result.error == "something broke"


class TestFlowRun:
    def test_defaults(self):
        run = FlowRun(flow_name="my_flow")
        assert run.flow_name == "my_flow"
        assert run.state == FlowState.PENDING
        assert run.trigger == TriggerType.MANUAL
        assert run.params == {}
        assert run.task_results == {}

    def test_unique_run_ids(self):
        run1 = FlowRun(flow_name="flow")
        run2 = FlowRun(flow_name="flow")
        assert run1.run_id != run2.run_id
