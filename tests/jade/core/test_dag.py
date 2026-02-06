"""Tests for jade.core.dag — DAG construction and topological sort."""

import pytest
from jade.core.dag import (
    DAG,
    CyclicDependencyError,
    DuplicateTaskError,
    MissingDependencyError,
)
from jade.core.models import TaskSpec


def _make_task(name: str, depends_on: list[str] | None = None) -> TaskSpec:
    return TaskSpec(name=name, func=lambda: None, depends_on=depends_on or [])


class TestDAGConstruction:
    def test_add_single_task(self):
        dag = DAG()
        dag.add_task(_make_task("a"))
        assert dag.task_count == 1
        assert "a" in dag.tasks

    def test_add_multiple_tasks(self):
        dag = DAG()
        dag.add_task(_make_task("a"))
        dag.add_task(_make_task("b"))
        dag.add_task(_make_task("c"))
        assert dag.task_count == 3

    def test_duplicate_task_raises(self):
        dag = DAG()
        dag.add_task(_make_task("a"))
        with pytest.raises(DuplicateTaskError):
            dag.add_task(_make_task("a"))


class TestTopologicalSort:
    def test_single_task(self):
        dag = DAG()
        dag.add_task(_make_task("a"))
        order = dag.resolve()
        assert [t.name for t in order] == ["a"]

    def test_linear_chain(self):
        dag = DAG()
        dag.add_task(_make_task("a"))
        dag.add_task(_make_task("b", depends_on=["a"]))
        dag.add_task(_make_task("c", depends_on=["b"]))
        order = dag.resolve()
        names = [t.name for t in order]
        assert names.index("a") < names.index("b") < names.index("c")

    def test_diamond_dependency(self):
        dag = DAG()
        dag.add_task(_make_task("a"))
        dag.add_task(_make_task("b", depends_on=["a"]))
        dag.add_task(_make_task("c", depends_on=["a"]))
        dag.add_task(_make_task("d", depends_on=["b", "c"]))
        order = dag.resolve()
        names = [t.name for t in order]
        assert names[0] == "a"
        assert names[-1] == "d"
        assert names.index("b") < names.index("d")
        assert names.index("c") < names.index("d")

    def test_fan_out(self):
        dag = DAG()
        dag.add_task(_make_task("root"))
        dag.add_task(_make_task("b1", depends_on=["root"]))
        dag.add_task(_make_task("b2", depends_on=["root"]))
        dag.add_task(_make_task("b3", depends_on=["root"]))
        order = dag.resolve()
        names = [t.name for t in order]
        assert names[0] == "root"
        assert set(names[1:]) == {"b1", "b2", "b3"}

    def test_independent_tasks(self):
        dag = DAG()
        dag.add_task(_make_task("x"))
        dag.add_task(_make_task("y"))
        dag.add_task(_make_task("z"))
        order = dag.resolve()
        assert len(order) == 3

    def test_cycle_detection(self):
        dag = DAG()
        dag.add_task(_make_task("a", depends_on=["b"]))
        dag.add_task(_make_task("b", depends_on=["a"]))
        with pytest.raises(CyclicDependencyError):
            dag.resolve()

    def test_missing_dependency(self):
        dag = DAG()
        dag.add_task(_make_task("a", depends_on=["missing"]))
        with pytest.raises(MissingDependencyError):
            dag.resolve()


class TestDAGValidation:
    def test_valid_dag(self):
        dag = DAG()
        dag.add_task(_make_task("a"))
        dag.add_task(_make_task("b", depends_on=["a"]))
        issues = dag.validate()
        assert issues == []

    def test_missing_dep_reported(self):
        dag = DAG()
        dag.add_task(_make_task("a", depends_on=["ghost"]))
        issues = dag.validate()
        assert len(issues) == 1
        assert "ghost" in issues[0]


class TestDAGTraversal:
    def test_get_upstream(self):
        dag = DAG()
        dag.add_task(_make_task("a"))
        dag.add_task(_make_task("b", depends_on=["a"]))
        dag.add_task(_make_task("c", depends_on=["b"]))
        upstream = dag.get_upstream("c")
        assert upstream == {"a", "b"}

    def test_get_downstream(self):
        dag = DAG()
        dag.add_task(_make_task("a"))
        dag.add_task(_make_task("b", depends_on=["a"]))
        dag.add_task(_make_task("c", depends_on=["a"]))
        downstream = dag.get_downstream("a")
        assert downstream == {"b", "c"}
