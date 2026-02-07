"""Tests for jade.core.state — state machine transitions."""

import pytest
from jade.core.models import FlowState, TaskState
from jade.core.state import (
    InvalidTransitionError,
    transition_flow,
    transition_task,
)


class TestTaskTransitions:
    def test_pending_to_running(self):
        result = transition_task(TaskState.PENDING, TaskState.RUNNING)
        assert result == TaskState.RUNNING

    def test_pending_to_skipped(self):
        result = transition_task(TaskState.PENDING, TaskState.SKIPPED)
        assert result == TaskState.SKIPPED

    def test_pending_to_upstream_failed(self):
        result = transition_task(TaskState.PENDING, TaskState.UPSTREAM_FAILED)
        assert result == TaskState.UPSTREAM_FAILED

    def test_running_to_success(self):
        result = transition_task(TaskState.RUNNING, TaskState.SUCCESS)
        assert result == TaskState.SUCCESS

    def test_running_to_failed(self):
        result = transition_task(TaskState.RUNNING, TaskState.FAILED)
        assert result == TaskState.FAILED

    def test_failed_to_pending_retry(self):
        result = transition_task(TaskState.FAILED, TaskState.PENDING)
        assert result == TaskState.PENDING

    def test_invalid_success_to_running(self):
        with pytest.raises(InvalidTransitionError):
            transition_task(TaskState.SUCCESS, TaskState.RUNNING)

    def test_invalid_pending_to_success(self):
        with pytest.raises(InvalidTransitionError):
            transition_task(TaskState.PENDING, TaskState.SUCCESS)

    def test_invalid_skipped_to_running(self):
        with pytest.raises(InvalidTransitionError):
            transition_task(TaskState.SKIPPED, TaskState.RUNNING)


class TestFlowTransitions:
    def test_pending_to_running(self):
        result = transition_flow(FlowState.PENDING, FlowState.RUNNING)
        assert result == FlowState.RUNNING

    def test_running_to_success(self):
        result = transition_flow(FlowState.RUNNING, FlowState.SUCCESS)
        assert result == FlowState.SUCCESS

    def test_running_to_failed(self):
        result = transition_flow(FlowState.RUNNING, FlowState.FAILED)
        assert result == FlowState.FAILED

    def test_invalid_pending_to_success(self):
        with pytest.raises(InvalidTransitionError):
            transition_flow(FlowState.PENDING, FlowState.SUCCESS)

    def test_invalid_success_to_running(self):
        with pytest.raises(InvalidTransitionError):
            transition_flow(FlowState.SUCCESS, FlowState.RUNNING)
