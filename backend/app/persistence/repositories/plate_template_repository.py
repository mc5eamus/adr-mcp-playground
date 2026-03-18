import json

from sqlalchemy.orm import Session

from app.domain.plate_template import PlateTemplate
from app.persistence.models import PlateTemplateModel


class PlateTemplateRepository:
    """Repository for PlateTemplate persistence operations."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_all(self) -> list[PlateTemplate]:
        rows = self._db.query(PlateTemplateModel).all()
        return [self._to_domain(r) for r in rows]

    def get_by_id(self, template_id: int) -> PlateTemplate | None:
        row = self._db.query(PlateTemplateModel).filter_by(id=template_id).first()
        return self._to_domain(row) if row else None

    def create(self, template: PlateTemplate) -> PlateTemplate:
        row = PlateTemplateModel(
            name=template.name,
            format_type=template.format_type,
            row_count=template.row_count,
            column_count=template.column_count,
            well_naming_scheme=template.well_naming_scheme,
            max_volume_per_well_ul=template.max_volume_per_well_ul,
            metadata_json=json.dumps(template.metadata) if template.metadata else None,
        )
        self._db.add(row)
        self._db.commit()
        self._db.refresh(row)
        return self._to_domain(row)

    def update(self, template_id: int, template: PlateTemplate) -> PlateTemplate | None:
        row = self._db.query(PlateTemplateModel).filter_by(id=template_id).first()
        if not row:
            return None
        row.name = template.name
        row.format_type = template.format_type
        row.row_count = template.row_count
        row.column_count = template.column_count
        row.well_naming_scheme = template.well_naming_scheme
        row.max_volume_per_well_ul = template.max_volume_per_well_ul
        row.metadata_json = json.dumps(template.metadata) if template.metadata else None
        self._db.commit()
        self._db.refresh(row)
        return self._to_domain(row)

    def delete(self, template_id: int) -> bool:
        row = self._db.query(PlateTemplateModel).filter_by(id=template_id).first()
        if not row:
            return False
        self._db.delete(row)
        self._db.commit()
        return True

    @staticmethod
    def _to_domain(row: PlateTemplateModel) -> PlateTemplate:
        return PlateTemplate(
            id=row.id,
            name=row.name,
            format_type=row.format_type,
            row_count=row.row_count,
            column_count=row.column_count,
            well_naming_scheme=row.well_naming_scheme,
            max_volume_per_well_ul=row.max_volume_per_well_ul,
            metadata=row.metadata_dict,
        )
