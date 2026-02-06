"""DAG construction and dependency resolution via topological sort."""

from __future__ import annotations

from collections import defaultdict, deque

from jade.core.models import TaskSpec


class CyclicDependencyError(Exception):
    """Raised when a DAG contains a cycle."""


class DuplicateTaskError(Exception):
    """Raised when a task name is registered twice."""


class MissingDependencyError(Exception):
    """Raised when a task depends on a non-existent task."""


class DAG:
    """Directed Acyclic Graph of tasks with dependency resolution.

    Tasks are added individually, dependencies are declared via
    task.depends_on, and resolve() returns execution order via
    Kahn's topological sort algorithm.
    """

    def __init__(self) -> None:
        self._tasks: dict[str, TaskSpec] = {}
        self._adjacency: dict[str, set[str]] = defaultdict(set)
        self._in_degree: dict[str, int] = {}

    @property
    def tasks(self) -> dict[str, TaskSpec]:
        """All registered tasks by name."""
        return dict(self._tasks)

    @property
    def task_count(self) -> int:
        return len(self._tasks)

    def add_task(self, spec: TaskSpec) -> None:
        """Register a task in the DAG."""
        if spec.name in self._tasks:
            raise DuplicateTaskError(f"Task '{spec.name}' already exists in DAG")
        self._tasks[spec.name] = spec
        if spec.name not in self._in_degree:
            self._in_degree[spec.name] = 0

    def build_edges(self) -> None:
        """Build the adjacency list and in-degree counts from task dependencies."""
        self._adjacency = defaultdict(set)
        self._in_degree = dict.fromkeys(self._tasks, 0)

        for name, spec in self._tasks.items():
            for dep_name in spec.depends_on:
                if dep_name not in self._tasks:
                    raise MissingDependencyError(
                        f"Task '{name}' depends on '{dep_name}' which is not in the DAG"
                    )
                self._adjacency[dep_name].add(name)
                self._in_degree[name] = self._in_degree.get(name, 0) + 1

    def resolve(self) -> list[TaskSpec]:
        """Return tasks in topologically sorted execution order.

        Uses Kahn's algorithm. Raises CyclicDependencyError if the
        graph contains a cycle.
        """
        self.build_edges()

        in_degree = dict(self._in_degree)
        queue: deque[str] = deque()

        for name, degree in in_degree.items():
            if degree == 0:
                queue.append(name)

        result: list[TaskSpec] = []
        while queue:
            name = queue.popleft()
            result.append(self._tasks[name])
            for neighbor in sorted(self._adjacency[name]):
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(result) != len(self._tasks):
            visited = {t.name for t in result}
            cycle_nodes = [n for n in self._tasks if n not in visited]
            raise CyclicDependencyError(f"DAG contains a cycle involving: {', '.join(cycle_nodes)}")

        return result

    def validate(self) -> list[str]:
        """Validate the DAG and return a list of issues (empty if valid)."""
        issues: list[str] = []

        for name, spec in self._tasks.items():
            for dep in spec.depends_on:
                if dep not in self._tasks:
                    issues.append(f"Task '{name}' depends on missing task '{dep}'")

        if not issues:
            try:
                self.resolve()
            except CyclicDependencyError as e:
                issues.append(str(e))

        return issues

    def get_upstream(self, task_name: str) -> set[str]:
        """Get all tasks that must complete before the given task."""
        upstream: set[str] = set()
        stack = list(self._tasks[task_name].depends_on)
        while stack:
            dep = stack.pop()
            if dep not in upstream:
                upstream.add(dep)
                stack.extend(self._tasks[dep].depends_on)
        return upstream

    def get_downstream(self, task_name: str) -> set[str]:
        """Get all tasks that depend on the given task."""
        self.build_edges()
        downstream: set[str] = set()
        stack = list(self._adjacency[task_name])
        while stack:
            dep = stack.pop()
            if dep not in downstream:
                downstream.add(dep)
                stack.extend(self._adjacency[dep])
        return downstream
