"""Run state machine — enforces valid lifecycle transitions.

States: Idle → Validating → Ready → Running → Paused → Completed/Failed/Cancelled
ADR-009: InvalidTransitionError uses Error suffix.
"""

from app.domain.enums import RunStatus


class InvalidTransitionError(Exception):
    """Raised when an invalid run state transition is attempted."""

    def __init__(self, current: RunStatus, target: RunStatus) -> None:
        self.current = current
        self.target = target
        valid = VALID_TRANSITIONS.get(current, set())
        super().__init__(
            f"Cannot transition from {current.value} to {target.value}. "
            f"Valid targets: {[s.value for s in valid]}"
        )


# Allowed state transitions
VALID_TRANSITIONS: dict[RunStatus, set[RunStatus]] = {
    RunStatus.IDLE: {RunStatus.VALIDATING, RunStatus.CANCELLED},
    RunStatus.VALIDATING: {RunStatus.READY, RunStatus.FAILED, RunStatus.CANCELLED},
    RunStatus.READY: {RunStatus.RUNNING, RunStatus.CANCELLED},
    RunStatus.RUNNING: {RunStatus.PAUSED, RunStatus.COMPLETED, RunStatus.FAILED, RunStatus.CANCELLED},
    RunStatus.PAUSED: {RunStatus.RUNNING, RunStatus.CANCELLED},
    RunStatus.COMPLETED: set(),
    RunStatus.FAILED: set(),
    RunStatus.CANCELLED: set(),
}


class RunStateMachine:
    """Enforces valid state transitions for a run lifecycle."""

    def __init__(self, initial_status: RunStatus = RunStatus.IDLE) -> None:
        self._status = initial_status

    @property
    def status(self) -> RunStatus:
        return self._status

    def transition(self, target: RunStatus) -> None:
        """Transition to a new state, raising InvalidTransitionError if invalid."""
        valid = VALID_TRANSITIONS.get(self._status, set())
        if target not in valid:
            raise InvalidTransitionError(self._status, target)
        self._status = target

    def validate(self) -> None:
        self.transition(RunStatus.VALIDATING)

    def mark_ready(self) -> None:
        self.transition(RunStatus.READY)

    def start(self) -> None:
        self.transition(RunStatus.RUNNING)

    def pause(self) -> None:
        self.transition(RunStatus.PAUSED)

    def resume(self) -> None:
        self.transition(RunStatus.RUNNING)

    def complete(self) -> None:
        self.transition(RunStatus.COMPLETED)

    def fail(self) -> None:
        self.transition(RunStatus.FAILED)

    def cancel(self) -> None:
        self.transition(RunStatus.CANCELLED)
