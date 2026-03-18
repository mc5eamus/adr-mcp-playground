"""Build a concrete transfer plan from protocol step definitions.

Resolves well references and generates individual TransferStep objects
ready for validation and execution.
"""

from app.domain.coordinates import generate_well_grid, is_valid_well
from app.domain.transfer_step import TransferStep


class TransferPlanBuildError(Exception):
    """Raised when a transfer plan cannot be built from step definitions."""

    def __init__(self, message: str, step_number: int | None = None) -> None:
        self.step_number = step_number
        super().__init__(message)


def build_transfer_plan(
    step_definitions: list[dict],
    source_plate_format: str = "96",
    target_plate_format: str = "96",
) -> list[TransferStep]:
    """Build a list of TransferStep objects from protocol step definitions.

    Each step definition dict can specify:
      - Explicit well pairs: source_well + target_well
      - Well ranges: source_wells + target_wells (lists of well IDs)
      - Full plate transfer: transfer_mode="full_plate" (all wells 1:1)

    Args:
        step_definitions: List of step definition dicts from a Protocol.
        source_plate_format: Plate format for the source plate ("96" or "384").
        target_plate_format: Plate format for the target plate ("96" or "384").

    Returns:
        Ordered list of TransferStep objects.
    """
    steps: list[TransferStep] = []
    global_step_number = 0

    for i, step_def in enumerate(step_definitions):
        transfer_mode = step_def.get("transfer_mode", "explicit")
        source_plate = step_def.get("source_plate", "source")
        target_plate = step_def.get("target_plate", "target")
        volume_ul = step_def.get("volume_ul")
        liquid_type = step_def.get("liquid_type", "aqueous")
        aspirate_speed = step_def.get("aspirate_speed")
        dispense_speed = step_def.get("dispense_speed")
        mix_before = step_def.get("mix_before", False)
        mix_after = step_def.get("mix_after", False)
        tip_strategy = step_def.get("tip_strategy", "new_tip")

        if volume_ul is None or volume_ul <= 0:
            msg = f"Step definition {i + 1}: volume_ul must be > 0"
            raise TransferPlanBuildError(msg, step_number=i + 1)

        if transfer_mode == "full_plate":
            well_pairs = _full_plate_pairs(
                source_plate_format, target_plate_format, i + 1
            )
        elif transfer_mode == "well_list":
            source_wells = step_def.get("source_wells", [])
            target_wells = step_def.get("target_wells", [])
            well_pairs = _well_list_pairs(
                source_wells,
                target_wells,
                source_plate_format,
                target_plate_format,
                i + 1,
            )
        else:
            # Explicit single well pair
            source_well = step_def.get("source_well")
            target_well = step_def.get("target_well")
            if not source_well or not target_well:
                msg = f"Step definition {i + 1}: source_well and target_well required for explicit mode"
                raise TransferPlanBuildError(msg, step_number=i + 1)
            _validate_well(source_well, source_plate_format, "source", i + 1)
            _validate_well(target_well, target_plate_format, "target", i + 1)
            well_pairs = [(source_well, target_well)]

        for src_well, tgt_well in well_pairs:
            global_step_number += 1
            steps.append(
                TransferStep(
                    step_number=global_step_number,
                    source_plate=source_plate,
                    source_well=src_well,
                    target_plate=target_plate,
                    target_well=tgt_well,
                    liquid_type=liquid_type,
                    requested_volume_ul=volume_ul,
                    aspirate_speed=aspirate_speed,
                    dispense_speed=dispense_speed,
                    mix_before=mix_before,
                    mix_after=mix_after,
                    tip_strategy=tip_strategy,
                )
            )

    return steps


def _full_plate_pairs(
    source_format: str, target_format: str, step_num: int
) -> list[tuple[str, str]]:
    """Generate 1:1 well pairs for a full plate transfer."""
    source_wells = generate_well_grid(source_format)
    target_wells = generate_well_grid(target_format)
    if len(source_wells) != len(target_wells):
        msg = (
            f"Step definition {step_num}: full_plate transfer requires matching formats, "
            f"got source={source_format} ({len(source_wells)} wells) "
            f"and target={target_format} ({len(target_wells)} wells)"
        )
        raise TransferPlanBuildError(msg, step_number=step_num)
    return list(zip(source_wells, target_wells))


def _well_list_pairs(
    source_wells: list[str],
    target_wells: list[str],
    source_format: str,
    target_format: str,
    step_num: int,
) -> list[tuple[str, str]]:
    """Validate and zip source/target well lists."""
    if len(source_wells) != len(target_wells):
        msg = (
            f"Step definition {step_num}: source_wells ({len(source_wells)}) "
            f"and target_wells ({len(target_wells)}) must have same length"
        )
        raise TransferPlanBuildError(msg, step_number=step_num)
    if not source_wells:
        msg = f"Step definition {step_num}: well lists cannot be empty"
        raise TransferPlanBuildError(msg, step_number=step_num)

    for well in source_wells:
        _validate_well(well, source_format, "source", step_num)
    for well in target_wells:
        _validate_well(well, target_format, "target", step_num)

    return list(zip(source_wells, target_wells))


def _validate_well(
    well_id: str, plate_format: str, role: str, step_num: int
) -> None:
    """Validate a single well ID against the plate format."""
    if not is_valid_well(well_id, plate_format):
        msg = (
            f"Step definition {step_num}: {role} well '{well_id}' "
            f"is invalid for {plate_format}-well format"
        )
        raise TransferPlanBuildError(msg, step_number=step_num)
