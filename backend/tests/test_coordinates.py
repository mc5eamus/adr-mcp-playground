import pytest

from app.domain.coordinates import (
    WELL_FORMATS,
    WellCoords,
    coords_to_well_id,
    generate_well_grid,
    is_valid_well,
    letter_to_row,
    row_to_letter,
    well_id_to_coords,
)


# --- row_to_letter / letter_to_row ---


class TestRowToLetter:
    def test_first_row(self):
        assert row_to_letter(0) == "A"

    def test_last_96_well_row(self):
        assert row_to_letter(7) == "H"

    def test_last_384_well_row(self):
        assert row_to_letter(15) == "P"

    def test_out_of_range_negative(self):
        with pytest.raises(ValueError):
            row_to_letter(-1)

    def test_out_of_range_high(self):
        with pytest.raises(ValueError):
            row_to_letter(26)


class TestLetterToRow:
    def test_uppercase(self):
        assert letter_to_row("A") == 0
        assert letter_to_row("H") == 7
        assert letter_to_row("P") == 15

    def test_lowercase(self):
        assert letter_to_row("a") == 0
        assert letter_to_row("p") == 15

    def test_invalid_multi_char(self):
        with pytest.raises(ValueError):
            letter_to_row("AB")

    def test_invalid_empty(self):
        with pytest.raises(ValueError):
            letter_to_row("")

    def test_invalid_digit(self):
        with pytest.raises(ValueError):
            letter_to_row("1")


# --- coords_to_well_id / well_id_to_coords ---


class TestCoordsToWellId:
    def test_a01(self):
        assert coords_to_well_id(0, 0) == "A01"

    def test_h12(self):
        assert coords_to_well_id(7, 11) == "H12"

    def test_p24(self):
        assert coords_to_well_id(15, 23) == "P24"

    def test_b10(self):
        assert coords_to_well_id(1, 9) == "B10"


class TestWellIdToCoords:
    def test_a01(self):
        assert well_id_to_coords("A01") == WellCoords(row=0, column=0)

    def test_h12(self):
        assert well_id_to_coords("H12") == WellCoords(row=7, column=11)

    def test_p24(self):
        assert well_id_to_coords("P24") == WellCoords(row=15, column=23)

    def test_a1_short_form(self):
        assert well_id_to_coords("A1") == WellCoords(row=0, column=0)

    def test_invalid_empty(self):
        with pytest.raises(ValueError):
            well_id_to_coords("")

    def test_invalid_too_long(self):
        with pytest.raises(ValueError):
            well_id_to_coords("A001")

    def test_invalid_no_column(self):
        with pytest.raises(ValueError):
            well_id_to_coords("A")

    def test_invalid_column_zero(self):
        with pytest.raises(ValueError):
            well_id_to_coords("A0")

    def test_invalid_non_numeric_column(self):
        with pytest.raises(ValueError):
            well_id_to_coords("AX")


# --- Round-trip ---


class TestRoundTrip:
    def test_96_well_all(self):
        for row in range(8):
            for col in range(12):
                well_id = coords_to_well_id(row, col)
                coords = well_id_to_coords(well_id)
                assert coords.row == row
                assert coords.column == col

    def test_384_well_all(self):
        for row in range(16):
            for col in range(24):
                well_id = coords_to_well_id(row, col)
                coords = well_id_to_coords(well_id)
                assert coords.row == row
                assert coords.column == col


# --- is_valid_well ---


class TestIsValidWell:
    def test_96_well_corners(self):
        assert is_valid_well("A01", "96") is True
        assert is_valid_well("A12", "96") is True
        assert is_valid_well("H01", "96") is True
        assert is_valid_well("H12", "96") is True

    def test_96_well_out_of_bounds(self):
        assert is_valid_well("A13", "96") is False  # column too high
        assert is_valid_well("I01", "96") is False  # row too high
        assert is_valid_well("P24", "96") is False  # 384-well only

    def test_384_well_corners(self):
        assert is_valid_well("A01", "384") is True
        assert is_valid_well("A24", "384") is True
        assert is_valid_well("P01", "384") is True
        assert is_valid_well("P24", "384") is True

    def test_384_well_out_of_bounds(self):
        assert is_valid_well("A25", "384") is False
        assert is_valid_well("Q01", "384") is False

    def test_invalid_format(self):
        assert is_valid_well("A01", "48") is False

    def test_invalid_well_id(self):
        assert is_valid_well("ZZ", "96") is False
        assert is_valid_well("", "96") is False


# --- generate_well_grid ---


class TestGenerateWellGrid:
    def test_96_well_count(self):
        grid = generate_well_grid("96")
        assert len(grid) == 96

    def test_384_well_count(self):
        grid = generate_well_grid("384")
        assert len(grid) == 384

    def test_96_well_first_last(self):
        grid = generate_well_grid("96")
        assert grid[0] == "A01"
        assert grid[-1] == "H12"

    def test_384_well_first_last(self):
        grid = generate_well_grid("384")
        assert grid[0] == "A01"
        assert grid[-1] == "P24"

    def test_96_well_row_order(self):
        grid = generate_well_grid("96")
        # First 12 should be row A
        assert all(w.startswith("A") for w in grid[:12])
        # Last 12 should be row H
        assert all(w.startswith("H") for w in grid[-12:])

    def test_unknown_format(self):
        with pytest.raises(ValueError):
            generate_well_grid("48")

    def test_all_wells_valid(self):
        for fmt in WELL_FORMATS:
            grid = generate_well_grid(fmt)
            for well_id in grid:
                assert is_valid_well(well_id, fmt), f"{well_id} invalid for {fmt}"
