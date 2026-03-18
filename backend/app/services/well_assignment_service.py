import json

from sqlalchemy.orm import Session

from app.domain.enums import WellStatus
from app.domain.well import Well
from app.persistence.models import WellModel


class WellAssignmentService:
    """Business logic for assigning samples, reagents, and controls to wells."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_wells_by_plate(self, plate_instance_id: int) -> list[Well]:
        rows = (
            self._db.query(WellModel)
            .filter_by(plate_instance_id=plate_instance_id)
            .order_by(WellModel.row, WellModel.column)
            .all()
        )
        return [self._to_domain(r) for r in rows]

    def get_well(self, plate_instance_id: int, well_id: str) -> Well | None:
        row = (
            self._db.query(WellModel)
            .filter_by(plate_instance_id=plate_instance_id, well_id=well_id)
            .first()
        )
        return self._to_domain(row) if row else None

    def assign_sample(
        self, plate_instance_id: int, well_id: str, sample_name: str, volume_ul: float | None = None
    ) -> Well:
        return self._assign(plate_instance_id, well_id, "sample", sample_name, volume_ul)

    def assign_reagent(
        self, plate_instance_id: int, well_id: str, reagent_name: str, volume_ul: float | None = None
    ) -> Well:
        return self._assign(plate_instance_id, well_id, "reagent", reagent_name, volume_ul)

    def assign_control(
        self, plate_instance_id: int, well_id: str, control_name: str, volume_ul: float | None = None
    ) -> Well:
        return self._assign(plate_instance_id, well_id, "control", control_name, volume_ul)

    def clear_well(self, plate_instance_id: int, well_id: str) -> Well | None:
        row = (
            self._db.query(WellModel)
            .filter_by(plate_instance_id=plate_instance_id, well_id=well_id)
            .first()
        )
        if not row:
            return None
        row.contents = None
        row.assigned_sample_or_reagent = None
        row.expected_volume_ul = None
        row.status = WellStatus.EMPTY.value
        self._db.commit()
        self._db.refresh(row)
        return self._to_domain(row)

    def _assign(
        self,
        plate_instance_id: int,
        well_id: str,
        content_type: str,
        name: str,
        volume_ul: float | None,
    ) -> Well:
        row = (
            self._db.query(WellModel)
            .filter_by(plate_instance_id=plate_instance_id, well_id=well_id)
            .first()
        )
        if row:
            row.contents = content_type
            row.assigned_sample_or_reagent = name
            row.expected_volume_ul = volume_ul
            row.status = WellStatus.ASSIGNED.value
        else:
            from app.domain.coordinates import well_id_to_coords

            coords = well_id_to_coords(well_id)
            row = WellModel(
                plate_instance_id=plate_instance_id,
                well_id=well_id,
                row=coords.row,
                column=coords.column,
                contents=content_type,
                assigned_sample_or_reagent=name,
                expected_volume_ul=volume_ul,
                status=WellStatus.ASSIGNED.value,
                flags_json="[]",
            )
            self._db.add(row)
        self._db.commit()
        self._db.refresh(row)
        return self._to_domain(row)

    @staticmethod
    def _to_domain(row: WellModel) -> Well:
        return Well(
            id=row.id,
            plate_instance_id=row.plate_instance_id,
            well_id=row.well_id,
            row=row.row,
            column=row.column,
            contents=row.contents,
            assigned_sample_or_reagent=row.assigned_sample_or_reagent,
            expected_volume_ul=row.expected_volume_ul,
            current_volume_ul=row.current_volume_ul,
            status=row.status,
            flags=json.loads(row.flags_json),
        )
