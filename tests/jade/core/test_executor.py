"""Tests for jade.core.executor — sequential task execution."""

from jade.core.dag import DAG
from jade.core.executor import SequentialExecutor
from jade.core.models import FlowRun, FlowState, RetryPolicy, TaskSpec, TaskState


def _make_task(
    name: str,
    func=None,
    depends_on: list[str] | None = None,
    retries: int = 0,
) -> TaskSpec:
    return TaskSpec(
        name=name,
        func=func or (lambda: {"done": True}),
        depends_on=depends_on or [],
        retries=RetryPolicy(max_retries=retries, delay_seconds=0.0),
    )


class TestSequentialExecutor:
    def test_single_task_success(self):
        dag = DAG()
        dag.add_task(_make_task("a", func=lambda: "ok"))

        executor = SequentialExecutor()
        run = FlowRun(flow_name="test")
        result = executor.run(dag, run)

        assert result.state == FlowState.SUCCESS
        assert result.task_results["a"].state == TaskState.SUCCESS
        assert result.task_results["a"].result == "ok"

    def test_chain_passes_results(self):
        dag = DAG()
        dag.add_task(_make_task("extract", func=lambda: {"rows": 10}))
        dag.add_task(
            _make_task(
                "transform",
                func=lambda deps: {"processed": deps["extract"]["rows"] * 2},
                depends_on=["extract"],
            )
        )

        executor = SequentialExecutor()
        run = FlowRun(flow_name="test")
        result = executor.run(dag, run)

        assert result.state == FlowState.SUCCESS
        assert result.task_results["transform"].result == {"processed": 20}

    def test_failed_task_marks_flow_failed(self):
        def fail():
            raise ValueError("boom")

        dag = DAG()
        dag.add_task(_make_task("a", func=fail))

        executor = SequentialExecutor()
        run = FlowRun(flow_name="test")
        result = executor.run(dag, run)

        assert result.state == FlowState.FAILED
        assert result.task_results["a"].state == TaskState.FAILED
        assert result.task_results["a"].error == "boom"

    def test_upstream_failure_propagates(self):
        def fail():
            raise ValueError("upstream broke")

        dag = DAG()
        dag.add_task(_make_task("a", func=fail))
        dag.add_task(_make_task("b", depends_on=["a"]))

        executor = SequentialExecutor()
        run = FlowRun(flow_name="test")
        result = executor.run(dag, run)

        assert result.state == FlowState.FAILED
        assert result.task_results["a"].state == TaskState.FAILED
        assert result.task_results["b"].state == TaskState.UPSTREAM_FAILED

    def test_retry_on_failure(self):
        call_count = 0

        def flaky():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ValueError(f"attempt {call_count}")
            return "finally"

        dag = DAG()
        dag.add_task(_make_task("flaky", func=flaky, retries=3))

        executor = SequentialExecutor()
        run = FlowRun(flow_name="test")
        result = executor.run(dag, run)

        assert result.state == FlowState.SUCCESS
        assert result.task_results["flaky"].state == TaskState.SUCCESS
        assert result.task_results["flaky"].attempt == 3

    def test_exhausted_retries(self):
        def always_fail():
            raise ValueError("nope")

        dag = DAG()
        dag.add_task(_make_task("doomed", func=always_fail, retries=2))

        executor = SequentialExecutor()
        run = FlowRun(flow_name="test")
        result = executor.run(dag, run)

        assert result.state == FlowState.FAILED
        assert result.task_results["doomed"].state == TaskState.FAILED
        assert result.task_results["doomed"].attempt == 3  # 1 + 2 retries

    def test_timestamps_recorded(self):
        dag = DAG()
        dag.add_task(_make_task("a"))

        executor = SequentialExecutor()
        run = FlowRun(flow_name="test")
        result = executor.run(dag, run)

        assert result.started_at is not None
        assert result.ended_at is not None
        assert result.task_results["a"].started_at is not None
        assert result.task_results["a"].ended_at is not None

    def test_multiple_independent_tasks(self):
        dag = DAG()
        dag.add_task(_make_task("x", func=lambda: "x"))
        dag.add_task(_make_task("y", func=lambda: "y"))
        dag.add_task(_make_task("z", func=lambda: "z"))

        executor = SequentialExecutor()
        run = FlowRun(flow_name="test")
        result = executor.run(dag, run)

        assert result.state == FlowState.SUCCESS
        assert len(result.task_results) == 3
