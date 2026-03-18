"""Plate coordinate utilities for well ID conversion and validation.

Supports 96-well (A-H, 1-12) and 384-well (A-P, 1-24) plate formats.
Standard alphanumeric naming: A01–H12 (96-well), A01–P24 (384-well).
"""

from dataclasses import dataclass

# Well format definitions
WELL_FORMATS: dict[str, dict[str, int]] = {
    "96": {"rows": 8, "columns": 12},
    "384": {"rows": 16, "columns": 24},
}


@dataclass(frozen=True)
class WellCoords:
    """Zero-indexed row/column coordinates for a well."""

    row: int
    column: int


def row_to_letter(row: int) -> str:
    """Convert a zero-indexed row number to a letter (0 → 'A', 7 → 'H', 15 → 'P')."""
    if row < 0 or row > 25:
        msg = f"Row index {row} is out of range (0-25)"
        raise ValueError(msg)
    return chr(ord("A") + row)


def letter_to_row(letter: str) -> int:
    """Convert a single uppercase letter to a zero-indexed row number ('A' → 0)."""
    if len(letter) != 1 or not letter.isalpha():
        msg = f"Invalid row letter: {letter!r}"
        raise ValueError(msg)
    upper = letter.upper()
    row = ord(upper) - ord("A")
    if row < 0 or row > 25:
        msg = f"Invalid row letter: {letter!r}"
        raise ValueError(msg)
    return row


def coords_to_well_id(row: int, column: int) -> str:
    """Convert zero-indexed row/column to a well ID string (e.g. 0, 0 → 'A01')."""
    letter = row_to_letter(row)
    return f"{letter}{column + 1:02d}"


def well_id_to_coords(well_id: str) -> WellCoords:
    """Parse a well ID string (e.g. 'A01', 'P24') into zero-indexed coordinates."""
    if len(well_id) < 2 or len(well_id) > 3:
        msg = f"Invalid well ID format: {well_id!r}"
        raise ValueError(msg)

    letter = well_id[0]
    col_str = well_id[1:]

    row = letter_to_row(letter)

    try:
        col_1based = int(col_str)
    except ValueError:
        msg = f"Invalid column in well ID: {well_id!r}"
        raise ValueError(msg) from None

    if col_1based < 1:
        msg = f"Column must be >= 1 in well ID: {well_id!r}"
        raise ValueError(msg)

    return WellCoords(row=row, column=col_1based - 1)


def is_valid_well(well_id: str, format_type: str) -> bool:
    """Check if a well ID is valid for the given plate format ('96' or '384')."""
    fmt = WELL_FORMATS.get(format_type)
    if not fmt:
        return False

    try:
        coords = well_id_to_coords(well_id)
    except ValueError:
        return False

    return 0 <= coords.row < fmt["rows"] and 0 <= coords.column < fmt["columns"]


def generate_well_grid(format_type: str) -> list[str]:
    """Generate all well IDs for a given plate format in row-major order."""
    fmt = WELL_FORMATS.get(format_type)
    if not fmt:
        msg = f"Unknown plate format: {format_type!r}"
        raise ValueError(msg)

    wells = []
    for row in range(fmt["rows"]):
        for col in range(fmt["columns"]):
            wells.append(coords_to_well_id(row, col))
    return wells
