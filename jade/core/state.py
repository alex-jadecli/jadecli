"""State machine for task and flow lifecycle transitions."""

from __future__ import annotations

from jade.core.models import FlowState, TaskState

# Valid state transitions for tasks
TASK_TRANSITIONS: dict[TaskState, set[TaskState]] = {
    TaskState.PENDING: {TaskState.RUNNING, TaskState.SKIPPED, TaskState.UPSTREAM_FAILED},
    TaskState.RUNNING: {TaskState.SUCCESS, TaskState.FAILED},
    TaskState.SUCCESS: set(),
    TaskState.FAILED: {TaskState.PENDING},  # retry
    TaskState.SKIPPED: set(),
    TaskState.UPSTREAM_FAILED: set(),
}

# Valid state transitions for flows
FLOW_TRANSITIONS: dict[FlowState, set[FlowState]] = {
    FlowState.PENDING: {FlowState.RUNNING},
    FlowState.RUNNING: {FlowState.SUCCESS, FlowState.FAILED},
    FlowState.SUCCESS: set(),
    FlowState.FAILED: set(),
}


class InvalidTransitionError(Exception):
    """Raised when an invalid state transition is attempted."""


def validate_task_transition(current: TaskState, target: TaskState) -> None:
    """Validate and raise if transition is not allowed."""
    allowed = TASK_TRANSITIONS.get(current, set())
    if target not in allowed:
        msg = f"Invalid task transition: {current.value} -> {target.value}"
        raise InvalidTransitionError(msg)


def validate_flow_transition(current: FlowState, target: FlowState) -> None:
    """Validate and raise if transition is not allowed."""
    allowed = FLOW_TRANSITIONS.get(current, set())
    if target not in allowed:
        msg = f"Invalid flow transition: {current.value} -> {target.value}"
        raise InvalidTransitionError(msg)


def transition_task(current: TaskState, target: TaskState) -> TaskState:
    """Transition a task to a new state, raising on invalid transition."""
    validate_task_transition(current, target)
    return target


def transition_flow(current: FlowState, target: FlowState) -> FlowState:
    """Transition a flow to a new state, raising on invalid transition."""
    validate_flow_transition(current, target)
    return target
