import pytest

from app.device.simulated_device import SimulatedDevice
from app.domain.enums import RunStatus
from app.domain.transfer_step import TransferStep
from app.services.run_orchestrator import RunOrchestrator


def _make_steps(count: int = 3) -> list[TransferStep]:
    return [
        TransferStep(
            step_number=i + 1,
            source_plate="source",
            source_well=f"A{i + 1:02d}",
            target_plate="target",
            target_well=f"B{i + 1:02d}",
            requested_volume_ul=50.0,
        )
        for i in range(count)
    ]


class TestOrchestratorHappyPath:
    def test_full_cycle_completes(self):
        device = SimulatedDevice()
        device.connect()
        steps = _make_steps(3)
        orch = RunOrchestrator(device, steps)
        orch.validate_and_prepare()
        result = orch.execute()
        assert result == RunStatus.COMPLETED
        assert len(orch.completed_steps) == 3
        assert len(orch.failed_steps) == 0

    def test_callbacks_called(self):
        device = SimulatedDevice()
        device.connect()
        started = []
        completed = []
        well_updates = []

        orch = RunOrchestrator(
            device,
            _make_steps(2),
            on_step_started=lambda n: started.append(n),
            on_step_completed=lambda n: completed.append(n),
            on_well_updated=lambda w, s: well_updates.append((w, s)),
        )
        orch.validate_and_prepare()
        orch.execute()

        assert started == [1, 2]
        assert completed == [1, 2]
        # 2 steps × 2 updates each (aspirated + dispensed)
        assert len(well_updates) == 4


class TestOrchestratorErrors:
    def test_error_stops_run(self):
        device = SimulatedDevice(error_rate=1.0)
        device.connect()
        orch = RunOrchestrator(device, _make_steps(3))
        orch.validate_and_prepare()
        result = orch.execute(continue_on_error=False)
        assert result == RunStatus.FAILED
        assert len(orch.failed_steps) == 1
        assert len(orch.completed_steps) == 0

    def test_continue_on_error(self):
        device = SimulatedDevice(error_rate=1.0)
        device.connect()
        errors = []
        orch = RunOrchestrator(
            device,
            _make_steps(3),
            on_error=lambda e: errors.append(e),
        )
        orch.validate_and_prepare()
        result = orch.execute(continue_on_error=True)
        # All steps fail but run continues
        assert result == RunStatus.COMPLETED
        assert len(errors) == 3

    def test_error_callback_has_details(self):
        device = SimulatedDevice(error_rate=1.0)
        device.connect()
        errors = []
        orch = RunOrchestrator(
            device, _make_steps(1), on_error=lambda e: errors.append(e)
        )
        orch.validate_and_prepare()
        orch.execute(continue_on_error=True)
        assert errors[0]["step_number"] == 1
        assert "error" in errors[0]


class TestOrchestratorCancel:
    def test_cancel_from_idle(self):
        device = SimulatedDevice()
        orch = RunOrchestrator(device, _make_steps())
        orch.cancel()
        assert orch.status == RunStatus.CANCELLED

    def test_cancel_from_ready(self):
        device = SimulatedDevice()
        orch = RunOrchestrator(device, _make_steps())
        orch.validate_and_prepare()
        orch.cancel()
        assert orch.status == RunStatus.CANCELLED


class TestOrchestratorDisconnected:
    def test_auto_connects_device(self):
        device = SimulatedDevice()
        # Not connected initially
        assert not device.is_connected()
        orch = RunOrchestrator(device, _make_steps(1))
        orch.validate_and_prepare()
        orch.execute()
        assert device.is_connected()
        assert orch.status == RunStatus.COMPLETED
