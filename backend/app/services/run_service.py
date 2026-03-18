from sqlalchemy.orm import Session

from app.domain.run import Run
from app.persistence.repositories.run_repository import RunRepository


class RunService:
    """Business logic for run setup and management."""

    def __init__(self, db: Session) -> None:
        self._repo = RunRepository(db)

    def get_all(self) -> list[Run]:
        return self._repo.get_all()

    def get_by_id(self, run_id: int) -> Run | None:
        return self._repo.get_by_id(run_id)

    def create_run(self, run: Run) -> Run:
        return self._repo.create(run)

    def assign_plates(
        self,
        run_id: int,
        plate_assignments: list[dict],
        position_mapping: dict,
    ) -> Run | None:
        existing = self._repo.get_by_id(run_id)
        if not existing:
            return None
        existing.plate_assignments = plate_assignments
        existing.position_mapping = position_mapping
        return self._repo.update(run_id, existing)

    def assign_device(self, run_id: int, device_id: int) -> Run | None:
        existing = self._repo.get_by_id(run_id)
        if not existing:
            return None
        existing.assigned_device_id = device_id
        return self._repo.update(run_id, existing)

    def update(self, run_id: int, run: Run) -> Run | None:
        return self._repo.update(run_id, run)
