"""Transfer plan validation engine.

Checks all FR-7 rules before a run can start:
- Well coordinate validity and bounds
- Plate format compatibility
- Volume limits (min/max per well)
- Duplicate target well assignments
- Reserved well conflicts
- Control well presence (if required)
"""

from app.domain.coordinates import is_valid_well
from app.domain.transfer_step import TransferStep
from app.services.validation.validation_error import ValidationResult


def validate_transfer_plan(
    steps: list[TransferStep],
    source_plate_format: str = "96",
    target_plate_format: str = "96",
    max_volume_per_well_ul: float = 200.0,
    min_volume_ul: float = 0.1,
    reserved_wells: set[str] | None = None,
    require_control_wells: bool = False,
    control_wells: set[str] | None = None,
) -> ValidationResult:
    """Validate a transfer plan against all FR-7 rules.

    Args:
        steps: List of TransferStep objects to validate.
        source_plate_format: Format of source plate ("96" or "384").
        target_plate_format: Format of target plate ("96" or "384").
        max_volume_per_well_ul: Maximum volume a target well can receive.
        min_volume_ul: Minimum volume for a single transfer.
        reserved_wells: Set of target well IDs that must not be used.
        require_control_wells: If True, at least one control well must be targeted.
        control_wells: Set of well IDs designated as control wells.

    Returns:
        ValidationResult with is_valid flag and any errors found.
    """
    result = ValidationResult(is_valid=True)
    reserved = reserved_wells or set()
    controls = control_wells or set()

    if not steps:
        result.add_error("EMPTY_PLAN", "Transfer plan has no steps")
        return result

    # Track cumulative volume per target well for duplicate/volume checks
    target_volume_map: dict[str, float] = {}
    has_control_target = False

    for step in steps:
        # --- Source well validation ---
        if not is_valid_well(step.source_well, source_plate_format):
            result.add_error(
                "INVALID_SOURCE_WELL",
                f"Source well '{step.source_well}' is invalid for {source_plate_format}-well format",
                well_reference=step.source_well,
                step_number=step.step_number,
            )

        # --- Target well validation ---
        if not is_valid_well(step.target_well, target_plate_format):
            result.add_error(
                "INVALID_TARGET_WELL",
                f"Target well '{step.target_well}' is invalid for {target_plate_format}-well format",
                well_reference=step.target_well,
                step_number=step.step_number,
            )

        # --- Volume bounds ---
        if step.requested_volume_ul < min_volume_ul:
            result.add_error(
                "VOLUME_TOO_LOW",
                f"Step {step.step_number}: volume {step.requested_volume_ul} µL "
                f"is below minimum {min_volume_ul} µL",
                well_reference=step.target_well,
                step_number=step.step_number,
            )

        # --- Reserved well check ---
        if step.target_well in reserved:
            result.add_error(
                "RESERVED_WELL",
                f"Target well '{step.target_well}' is reserved and cannot be used",
                well_reference=step.target_well,
                step_number=step.step_number,
            )

        # --- Accumulate target volume ---
        target_volume_map[step.target_well] = (
            target_volume_map.get(step.target_well, 0.0) + step.requested_volume_ul
        )

        # --- Track control wells ---
        if step.target_well in controls:
            has_control_target = True

    # --- Check cumulative volume limits ---
    for well_id, total_volume in target_volume_map.items():
        if total_volume > max_volume_per_well_ul:
            result.add_error(
                "VOLUME_EXCEEDED",
                f"Target well '{well_id}' would receive {total_volume} µL, "
                f"exceeding max {max_volume_per_well_ul} µL",
                well_reference=well_id,
            )

    # --- Check duplicate target assignments (same well targeted multiple times) ---
    duplicate_targets = {
        well: count
        for well, count in _count_target_assignments(steps).items()
        if count > 1
    }
    for well_id, count in duplicate_targets.items():
        result.add_error(
            "DUPLICATE_TARGET",
            f"Target well '{well_id}' is assigned {count} times",
            well_reference=well_id,
        )

    # --- Control well presence ---
    if require_control_wells and not has_control_target:
        result.add_error(
            "MISSING_CONTROL_WELLS",
            "Protocol requires control wells but none are targeted in the transfer plan",
        )

    return result


def _count_target_assignments(steps: list[TransferStep]) -> dict[str, int]:
    """Count how many times each target well appears."""
    counts: dict[str, int] = {}
    for step in steps:
        counts[step.target_well] = counts.get(step.target_well, 0) + 1
    return counts
