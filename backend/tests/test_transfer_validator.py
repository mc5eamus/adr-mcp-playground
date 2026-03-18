import pytest

from app.domain.transfer_step import TransferStep
from app.services.validation.transfer_validator import validate_transfer_plan


def _step(
    step_number: int = 1,
    source_well: str = "A01",
    target_well: str = "A01",
    volume: float = 50.0,
    **kwargs,
) -> TransferStep:
    return TransferStep(
        step_number=step_number,
        source_plate="source",
        source_well=source_well,
        target_plate="target",
        target_well=target_well,
        requested_volume_ul=volume,
        **kwargs,
    )


class TestValidPlan:
    def test_single_step_valid(self):
        result = validate_transfer_plan([_step()])
        assert result.is_valid is True
        assert len(result.errors) == 0

    def test_multiple_steps_valid(self):
        steps = [
            _step(1, "A01", "B01"),
            _step(2, "A02", "B02"),
            _step(3, "A03", "B03"),
        ]
        result = validate_transfer_plan(steps)
        assert result.is_valid is True

    def test_384_well_valid(self):
        result = validate_transfer_plan(
            [_step(source_well="P24", target_well="P24")],
            source_plate_format="384",
            target_plate_format="384",
        )
        assert result.is_valid is True


class TestEmptyPlan:
    def test_empty_returns_error(self):
        result = validate_transfer_plan([])
        assert result.is_valid is False
        assert result.errors[0].code == "EMPTY_PLAN"


class TestWellBounds:
    def test_invalid_source_well(self):
        result = validate_transfer_plan(
            [_step(source_well="Z99")],
            source_plate_format="96",
        )
        assert result.is_valid is False
        assert any(e.code == "INVALID_SOURCE_WELL" for e in result.errors)

    def test_invalid_target_well(self):
        result = validate_transfer_plan(
            [_step(target_well="I01")],
            target_plate_format="96",
        )
        assert result.is_valid is False
        assert any(e.code == "INVALID_TARGET_WELL" for e in result.errors)

    def test_96_well_out_of_bounds_column(self):
        result = validate_transfer_plan(
            [_step(source_well="A13")],
            source_plate_format="96",
        )
        assert result.is_valid is False

    def test_source_valid_for_384_but_not_96(self):
        # P24 is valid for 384 but not for 96
        result_96 = validate_transfer_plan(
            [_step(source_well="P24")],
            source_plate_format="96",
        )
        result_384 = validate_transfer_plan(
            [_step(source_well="P24")],
            source_plate_format="384",
        )
        assert result_96.is_valid is False
        assert result_384.is_valid is True


class TestVolumeLimits:
    def test_volume_below_minimum(self):
        result = validate_transfer_plan(
            [_step(volume=0.01)],
            min_volume_ul=0.1,
        )
        assert result.is_valid is False
        assert any(e.code == "VOLUME_TOO_LOW" for e in result.errors)

    def test_volume_at_minimum_valid(self):
        result = validate_transfer_plan(
            [_step(volume=0.1)],
            min_volume_ul=0.1,
        )
        assert result.is_valid is True

    def test_cumulative_volume_exceeds_max(self):
        steps = [
            _step(1, "A01", "B01", volume=150.0),
            _step(2, "A02", "B01", volume=100.0),
        ]
        result = validate_transfer_plan(steps, max_volume_per_well_ul=200.0)
        assert result.is_valid is False
        assert any(e.code == "VOLUME_EXCEEDED" for e in result.errors)

    def test_cumulative_volume_within_max(self):
        steps = [
            _step(1, "A01", "B01", volume=100.0),
            _step(2, "A02", "B01", volume=100.0),
        ]
        result = validate_transfer_plan(steps, max_volume_per_well_ul=200.0)
        # Volume is exactly at max — valid
        assert all(e.code != "VOLUME_EXCEEDED" for e in result.errors)


class TestDuplicateTargets:
    def test_duplicate_target_detected(self):
        steps = [
            _step(1, "A01", "B01"),
            _step(2, "A02", "B01"),
        ]
        result = validate_transfer_plan(steps)
        assert any(e.code == "DUPLICATE_TARGET" for e in result.errors)

    def test_unique_targets_no_error(self):
        steps = [
            _step(1, "A01", "B01"),
            _step(2, "A02", "B02"),
        ]
        result = validate_transfer_plan(steps)
        assert all(e.code != "DUPLICATE_TARGET" for e in result.errors)


class TestReservedWells:
    def test_reserved_well_blocked(self):
        result = validate_transfer_plan(
            [_step(target_well="H12")],
            reserved_wells={"H12"},
        )
        assert result.is_valid is False
        assert any(e.code == "RESERVED_WELL" for e in result.errors)

    def test_non_reserved_well_allowed(self):
        result = validate_transfer_plan(
            [_step(target_well="A01")],
            reserved_wells={"H12"},
        )
        assert all(e.code != "RESERVED_WELL" for e in result.errors)


class TestControlWells:
    def test_missing_control_wells_when_required(self):
        result = validate_transfer_plan(
            [_step(target_well="A01")],
            require_control_wells=True,
            control_wells={"H01", "H02"},
        )
        assert result.is_valid is False
        assert any(e.code == "MISSING_CONTROL_WELLS" for e in result.errors)

    def test_control_wells_present(self):
        result = validate_transfer_plan(
            [_step(1, "A01", "H01"), _step(2, "A02", "B01")],
            require_control_wells=True,
            control_wells={"H01", "H02"},
        )
        assert all(e.code != "MISSING_CONTROL_WELLS" for e in result.errors)

    def test_control_wells_not_required(self):
        result = validate_transfer_plan(
            [_step(target_well="A01")],
            require_control_wells=False,
        )
        assert all(e.code != "MISSING_CONTROL_WELLS" for e in result.errors)


class TestMultipleErrors:
    def test_multiple_errors_accumulated(self):
        """A plan can have multiple independent errors."""
        steps = [
            _step(1, "Z99", "B01", volume=0.001),  # invalid source + too low volume
            _step(2, "A01", "I01"),  # invalid target for 96
        ]
        result = validate_transfer_plan(
            steps,
            source_plate_format="96",
            target_plate_format="96",
            min_volume_ul=0.1,
        )
        assert result.is_valid is False
        codes = {e.code for e in result.errors}
        assert "INVALID_SOURCE_WELL" in codes
        assert "VOLUME_TOO_LOW" in codes
        assert "INVALID_TARGET_WELL" in codes

    def test_error_includes_step_number(self):
        result = validate_transfer_plan(
            [_step(step_number=42, source_well="Z99")],
        )
        error = next(e for e in result.errors if e.code == "INVALID_SOURCE_WELL")
        assert error.step_number == 42
        assert error.well_reference == "Z99"
