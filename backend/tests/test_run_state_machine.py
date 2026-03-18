import pytest

from app.domain.enums import RunStatus
from app.services.run_state_machine import InvalidTransitionError, RunStateMachine


class TestValidTransitions:
    def test_idle_to_validating(self):
        sm = RunStateMachine()
        sm.validate()
        assert sm.status == RunStatus.VALIDATING

    def test_validating_to_ready(self):
        sm = RunStateMachine()
        sm.validate()
        sm.mark_ready()
        assert sm.status == RunStatus.READY

    def test_ready_to_running(self):
        sm = RunStateMachine()
        sm.validate()
        sm.mark_ready()
        sm.start()
        assert sm.status == RunStatus.RUNNING

    def test_running_to_paused(self):
        sm = RunStateMachine()
        sm.validate()
        sm.mark_ready()
        sm.start()
        sm.pause()
        assert sm.status == RunStatus.PAUSED

    def test_paused_to_running(self):
        sm = RunStateMachine()
        sm.validate()
        sm.mark_ready()
        sm.start()
        sm.pause()
        sm.resume()
        assert sm.status == RunStatus.RUNNING

    def test_running_to_completed(self):
        sm = RunStateMachine()
        sm.validate()
        sm.mark_ready()
        sm.start()
        sm.complete()
        assert sm.status == RunStatus.COMPLETED

    def test_running_to_failed(self):
        sm = RunStateMachine()
        sm.validate()
        sm.mark_ready()
        sm.start()
        sm.fail()
        assert sm.status == RunStatus.FAILED

    def test_idle_to_cancelled(self):
        sm = RunStateMachine()
        sm.cancel()
        assert sm.status == RunStatus.CANCELLED

    def test_running_to_cancelled(self):
        sm = RunStateMachine()
        sm.validate()
        sm.mark_ready()
        sm.start()
        sm.cancel()
        assert sm.status == RunStatus.CANCELLED

    def test_paused_to_cancelled(self):
        sm = RunStateMachine()
        sm.validate()
        sm.mark_ready()
        sm.start()
        sm.pause()
        sm.cancel()
        assert sm.status == RunStatus.CANCELLED


class TestInvalidTransitions:
    def test_idle_to_running_rejected(self):
        sm = RunStateMachine()
        with pytest.raises(InvalidTransitionError) as exc_info:
            sm.start()
        assert exc_info.value.current == RunStatus.IDLE
        assert exc_info.value.target == RunStatus.RUNNING

    def test_running_to_idle_rejected(self):
        sm = RunStateMachine(RunStatus.RUNNING)
        with pytest.raises(InvalidTransitionError):
            sm.transition(RunStatus.IDLE)

    def test_completed_to_anything_rejected(self):
        sm = RunStateMachine(RunStatus.COMPLETED)
        for target in RunStatus:
            if target != RunStatus.COMPLETED:
                with pytest.raises(InvalidTransitionError):
                    sm.transition(target)

    def test_failed_to_anything_rejected(self):
        sm = RunStateMachine(RunStatus.FAILED)
        for target in RunStatus:
            if target != RunStatus.FAILED:
                with pytest.raises(InvalidTransitionError):
                    sm.transition(target)

    def test_cancelled_to_anything_rejected(self):
        sm = RunStateMachine(RunStatus.CANCELLED)
        for target in RunStatus:
            if target != RunStatus.CANCELLED:
                with pytest.raises(InvalidTransitionError):
                    sm.transition(target)

    def test_ready_to_completed_rejected(self):
        sm = RunStateMachine(RunStatus.READY)
        with pytest.raises(InvalidTransitionError):
            sm.complete()

    def test_validating_to_running_rejected(self):
        sm = RunStateMachine(RunStatus.VALIDATING)
        with pytest.raises(InvalidTransitionError):
            sm.start()


class TestErrorMessage:
    def test_error_includes_valid_targets(self):
        sm = RunStateMachine()
        with pytest.raises(InvalidTransitionError, match="Valid targets"):
            sm.start()

    def test_error_includes_states(self):
        sm = RunStateMachine()
        with pytest.raises(InvalidTransitionError, match="idle"):
            sm.start()
