"""Run orchestration engine.

Coordinates the execution of a run: validates transfer plan, iterates steps,
calls DeviceProtocol methods, and tracks per-well state.
"""

from app.device.protocol import DeviceProtocol
from app.domain.enums import RunStatus
from app.domain.transfer_step import TransferStep
from app.services.run_state_machine import RunStateMachine


class RunOrchestrator:
    """Orchestrates a dispensing run through its lifecycle."""

    def __init__(
        self,
        device: DeviceProtocol,
        steps: list[TransferStep],
        on_step_started: callable | None = None,
        on_step_completed: callable | None = None,
        on_well_updated: callable | None = None,
        on_error: callable | None = None,
    ) -> None:
        self._device = device
        self._steps = steps
        self._state_machine = RunStateMachine(RunStatus.IDLE)
        self._completed_steps: list[int] = []
        self._failed_steps: list[dict] = []
        self._on_step_started = on_step_started
        self._on_step_completed = on_step_completed
        self._on_well_updated = on_well_updated
        self._on_error = on_error

    @property
    def status(self) -> RunStatus:
        return self._state_machine.status

    @property
    def completed_steps(self) -> list[int]:
        return list(self._completed_steps)

    @property
    def failed_steps(self) -> list[dict]:
        return list(self._failed_steps)

    @property
    def is_paused(self) -> bool:
        return self._state_machine.status == RunStatus.PAUSED

    def validate_and_prepare(self) -> None:
        """Move run from Idle → Validating → Ready."""
        self._state_machine.validate()
        # Validation logic would run here (already done via transfer_validator)
        self._state_machine.mark_ready()

    def execute(self, *, continue_on_error: bool = False) -> RunStatus:
        """Execute all transfer steps. Returns final status."""
        self._state_machine.start()

        if not self._device.is_connected():
            self._device.connect()

        for step in self._steps:
            # Check if paused
            if self.is_paused:
                return self.status

            if self._on_step_started:
                self._on_step_started(step.step_number)

            try:
                # Aspirate from source
                self._device.aspirate(
                    step.source_well,
                    step.requested_volume_ul,
                    step.aspirate_speed,
                )
                if self._on_well_updated:
                    self._on_well_updated(step.source_well, "aspirated")

                # Dispense to target
                self._device.dispense(
                    step.target_well,
                    step.requested_volume_ul,
                    step.dispense_speed,
                )
                if self._on_well_updated:
                    self._on_well_updated(step.target_well, "dispensed")

                self._completed_steps.append(step.step_number)
                if self._on_step_completed:
                    self._on_step_completed(step.step_number)

            except Exception as exc:
                error_info = {
                    "step_number": step.step_number,
                    "source_well": step.source_well,
                    "target_well": step.target_well,
                    "error": str(exc),
                }
                self._failed_steps.append(error_info)

                if self._on_error:
                    self._on_error(error_info)

                if not continue_on_error:
                    self._state_machine.fail()
                    return self.status

        self._state_machine.complete()
        return self.status

    def pause(self) -> None:
        self._state_machine.pause()

    def resume(self) -> RunStatus:
        """Resume a paused run — re-executes remaining steps."""
        self._state_machine.resume()
        remaining = [
            s for s in self._steps if s.step_number not in self._completed_steps
        ]
        if not remaining:
            self._state_machine.complete()
            return self.status

        for step in remaining:
            if self.is_paused:
                return self.status
            try:
                self._device.aspirate(
                    step.source_well, step.requested_volume_ul, step.aspirate_speed
                )
                self._device.dispense(
                    step.target_well, step.requested_volume_ul, step.dispense_speed
                )
                self._completed_steps.append(step.step_number)
            except Exception as exc:
                self._failed_steps.append(
                    {"step_number": step.step_number, "error": str(exc)}
                )
                self._state_machine.fail()
                return self.status

        self._state_machine.complete()
        return self.status

    def cancel(self) -> None:
        self._state_machine.cancel()
