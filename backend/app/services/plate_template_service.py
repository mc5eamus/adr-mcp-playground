from sqlalchemy.orm import Session

from app.domain.plate_template import PlateTemplate
from app.persistence.repositories.plate_template_repository import PlateTemplateRepository


class PlateTemplateService:
    """Business logic for plate template management."""

    def __init__(self, db: Session) -> None:
        self._repo = PlateTemplateRepository(db)

    def get_all(self) -> list[PlateTemplate]:
        return self._repo.get_all()

    def get_by_id(self, template_id: int) -> PlateTemplate | None:
        return self._repo.get_by_id(template_id)

    def create(self, template: PlateTemplate) -> PlateTemplate:
        return self._repo.create(template)

    def update(self, template_id: int, template: PlateTemplate) -> PlateTemplate | None:
        return self._repo.update(template_id, template)

    def delete(self, template_id: int) -> bool:
        return self._repo.delete(template_id)
