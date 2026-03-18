"""Import/export plate maps in CSV and JSON formats.

CSV format:
  well_id,contents,assigned_sample_or_reagent,expected_volume_ul,status
  A01,sample,Sample-1,50.0,assigned
  A02,reagent,Buffer-X,100.0,assigned

JSON format:
  [{"well_id": "A01", "contents": "sample", ...}, ...]
"""

import csv
import io
import json

from app.domain.coordinates import is_valid_well, well_id_to_coords
from app.domain.well import Well


def export_plate_map_csv(wells: list[Well]) -> str:
    """Export a list of wells to CSV string."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        ["well_id", "contents", "assigned_sample_or_reagent", "expected_volume_ul", "status"]
    )
    for w in sorted(wells, key=lambda x: (x.row, x.column)):
        writer.writerow(
            [
                w.well_id,
                w.contents or "",
                w.assigned_sample_or_reagent or "",
                w.expected_volume_ul if w.expected_volume_ul is not None else "",
                w.status,
            ]
        )
    return output.getvalue()


def export_plate_map_json(wells: list[Well]) -> str:
    """Export a list of wells to JSON string."""
    data = [
        {
            "well_id": w.well_id,
            "contents": w.contents,
            "assigned_sample_or_reagent": w.assigned_sample_or_reagent,
            "expected_volume_ul": w.expected_volume_ul,
            "status": w.status,
        }
        for w in sorted(wells, key=lambda x: (x.row, x.column))
    ]
    return json.dumps(data, indent=2)


def import_plate_map_csv(
    csv_content: str, plate_instance_id: int, plate_format: str = "96"
) -> list[Well]:
    """Parse a CSV string into Well objects."""
    reader = csv.DictReader(io.StringIO(csv_content))
    wells: list[Well] = []
    for row in reader:
        well_id = row["well_id"].strip().upper()
        if not is_valid_well(well_id, plate_format):
            msg = f"Invalid well ID '{well_id}' for {plate_format}-well format"
            raise ValueError(msg)
        coords = well_id_to_coords(well_id)
        vol_str = row.get("expected_volume_ul", "")
        wells.append(
            Well(
                plate_instance_id=plate_instance_id,
                well_id=well_id,
                row=coords.row,
                column=coords.column,
                contents=row.get("contents") or None,
                assigned_sample_or_reagent=row.get("assigned_sample_or_reagent") or None,
                expected_volume_ul=float(vol_str) if vol_str else None,
                status=row.get("status", "empty"),
            )
        )
    return wells


def import_plate_map_json(
    json_content: str, plate_instance_id: int, plate_format: str = "96"
) -> list[Well]:
    """Parse a JSON string into Well objects."""
    data = json.loads(json_content)
    wells: list[Well] = []
    for item in data:
        well_id = item["well_id"].strip().upper()
        if not is_valid_well(well_id, plate_format):
            msg = f"Invalid well ID '{well_id}' for {plate_format}-well format"
            raise ValueError(msg)
        coords = well_id_to_coords(well_id)
        wells.append(
            Well(
                plate_instance_id=plate_instance_id,
                well_id=well_id,
                row=coords.row,
                column=coords.column,
                contents=item.get("contents"),
                assigned_sample_or_reagent=item.get("assigned_sample_or_reagent"),
                expected_volume_ul=item.get("expected_volume_ul"),
                status=item.get("status", "empty"),
            )
        )
    return wells
