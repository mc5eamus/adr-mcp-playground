import json
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.domain.run import Run
from app.persistence.models import RunModel


class RunRepository:
    """Repository for Run persistence operations."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_all(self) -> list[Run]:
        rows = self._db.query(RunModel).order_by(RunModel.id.desc()).all()
        return [self._to_domain(r) for r in rows]

    def get_by_id(self, run_id: int) -> Run | None:
        row = self._db.query(RunModel).filter_by(id=run_id).first()
        return self._to_domain(row) if row else None

    def create(self, run: Run) -> Run:
        now = datetime.now(timezone.utc)
        row = RunModel(
            protocol_id=run.protocol_id,
            operator=run.operator,
            assigned_device_id=run.assigned_device_id,
            plate_assignments_json=json.dumps(run.plate_assignments),
            position_mapping_json=json.dumps(run.position_mapping),
            transfer_plan_json=json.dumps(run.transfer_plan),
            status=run.status,
            created_at=now,
            execution_log_json=json.dumps(run.execution_log),
            summary_result_json=json.dumps(run.summary_result)
            if run.summary_result
            else None,
        )
        self._db.add(row)
        self._db.commit()
        self._db.refresh(row)
        return self._to_domain(row)

    def update(self, run_id: int, run: Run) -> Run | None:
        row = self._db.query(RunModel).filter_by(id=run_id).first()
        if not row:
            return None
        row.protocol_id = run.protocol_id
        row.operator = run.operator
        row.assigned_device_id = run.assigned_device_id
        row.plate_assignments_json = json.dumps(run.plate_assignments)
        row.position_mapping_json = json.dumps(run.position_mapping)
        row.transfer_plan_json = json.dumps(run.transfer_plan)
        row.status = run.status
        row.started_at = run.started_at
        row.completed_at = run.completed_at
        row.execution_log_json = json.dumps(run.execution_log)
        row.summary_result_json = (
            json.dumps(run.summary_result) if run.summary_result else None
        )
        self._db.commit()
        self._db.refresh(row)
        return self._to_domain(row)

    @staticmethod
    def _to_domain(row: RunModel) -> Run:
        return Run(
            id=row.id,
            protocol_id=row.protocol_id,
            operator=row.operator,
            assigned_device_id=row.assigned_device_id,
            plate_assignments=json.loads(row.plate_assignments_json),
            position_mapping=json.loads(row.position_mapping_json),
            transfer_plan=json.loads(row.transfer_plan_json),
            status=row.status,
            created_at=row.created_at,
            started_at=row.started_at,
            completed_at=row.completed_at,
            execution_log=json.loads(row.execution_log_json),
            summary_result=json.loads(row.summary_result_json)
            if row.summary_result_json
            else None,
        )
