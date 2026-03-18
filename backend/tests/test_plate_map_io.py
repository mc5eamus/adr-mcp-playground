import pytest

from app.domain.enums import WellStatus
from app.domain.well import Well
from app.services.plate_map_io import (
    export_plate_map_csv,
    export_plate_map_json,
    import_plate_map_csv,
    import_plate_map_json,
)


def _well(
    well_id: str,
    row: int,
    col: int,
    contents: str | None = "sample",
    name: str | None = "Sample-1",
    volume: float | None = 50.0,
) -> Well:
    return Well(
        plate_instance_id=1,
        well_id=well_id,
        row=row,
        column=col,
        contents=contents,
        assigned_sample_or_reagent=name,
        expected_volume_ul=volume,
        status=WellStatus.ASSIGNED if contents else WellStatus.EMPTY,
    )


SAMPLE_WELLS = [
    _well("A01", 0, 0, "sample", "Sample-1", 50.0),
    _well("A02", 0, 1, "reagent", "Buffer-X", 100.0),
    _well("B01", 1, 0, "control", "NTC", 25.0),
    _well("B02", 1, 1, None, None, None),
]


class TestCsvRoundTrip:
    def test_export_then_import(self):
        csv_str = export_plate_map_csv(SAMPLE_WELLS)
        imported = import_plate_map_csv(csv_str, plate_instance_id=2)
        assert len(imported) == 4
        assert imported[0].well_id == "A01"
        assert imported[0].contents == "sample"
        assert imported[0].assigned_sample_or_reagent == "Sample-1"
        assert imported[0].expected_volume_ul == 50.0

    def test_csv_preserves_reagent(self):
        csv_str = export_plate_map_csv(SAMPLE_WELLS)
        imported = import_plate_map_csv(csv_str, plate_instance_id=2)
        reagent = next(w for w in imported if w.well_id == "A02")
        assert reagent.contents == "reagent"
        assert reagent.assigned_sample_or_reagent == "Buffer-X"
        assert reagent.expected_volume_ul == 100.0

    def test_csv_empty_well_round_trip(self):
        csv_str = export_plate_map_csv(SAMPLE_WELLS)
        imported = import_plate_map_csv(csv_str, plate_instance_id=2)
        empty = next(w for w in imported if w.well_id == "B02")
        assert empty.contents is None
        assert empty.assigned_sample_or_reagent is None

    def test_csv_has_header(self):
        csv_str = export_plate_map_csv(SAMPLE_WELLS)
        lines = csv_str.strip().split("\n")
        assert lines[0].startswith("well_id,")

    def test_csv_invalid_well_raises(self):
        bad_csv = "well_id,contents,assigned_sample_or_reagent,expected_volume_ul,status\nZ99,sample,X,50,assigned\n"
        with pytest.raises(ValueError, match="Invalid well ID"):
            import_plate_map_csv(bad_csv, plate_instance_id=1, plate_format="96")


class TestJsonRoundTrip:
    def test_export_then_import(self):
        json_str = export_plate_map_json(SAMPLE_WELLS)
        imported = import_plate_map_json(json_str, plate_instance_id=2)
        assert len(imported) == 4
        assert imported[0].well_id == "A01"
        assert imported[0].contents == "sample"

    def test_json_preserves_control(self):
        json_str = export_plate_map_json(SAMPLE_WELLS)
        imported = import_plate_map_json(json_str, plate_instance_id=2)
        ctrl = next(w for w in imported if w.well_id == "B01")
        assert ctrl.contents == "control"
        assert ctrl.assigned_sample_or_reagent == "NTC"

    def test_json_invalid_well_raises(self):
        bad_json = '[{"well_id": "Z99", "contents": "sample"}]'
        with pytest.raises(ValueError, match="Invalid well ID"):
            import_plate_map_json(bad_json, plate_instance_id=1, plate_format="96")


class TestCrossFormat:
    def test_csv_to_json_round_trip(self):
        """Export as CSV, import, re-export as JSON, import again — data matches."""
        csv_str = export_plate_map_csv(SAMPLE_WELLS)
        from_csv = import_plate_map_csv(csv_str, plate_instance_id=2)

        json_str = export_plate_map_json(from_csv)
        from_json = import_plate_map_json(json_str, plate_instance_id=3)

        assert len(from_json) == len(SAMPLE_WELLS)
        for orig, reimported in zip(
            sorted(SAMPLE_WELLS, key=lambda w: w.well_id),
            sorted(from_json, key=lambda w: w.well_id),
        ):
            assert orig.well_id == reimported.well_id
            assert orig.contents == reimported.contents


class TestPlateFormat384:
    def test_384_well_valid(self):
        wells = [_well("P24", 15, 23, "sample", "S-384", 10.0)]
        csv_str = export_plate_map_csv(wells)
        imported = import_plate_map_csv(csv_str, plate_instance_id=1, plate_format="384")
        assert len(imported) == 1
        assert imported[0].well_id == "P24"

    def test_384_well_rejected_in_96_format(self):
        csv_str = "well_id,contents,assigned_sample_or_reagent,expected_volume_ul,status\nP24,sample,S,10,assigned\n"
        with pytest.raises(ValueError):
            import_plate_map_csv(csv_str, plate_instance_id=1, plate_format="96")
