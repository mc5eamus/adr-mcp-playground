import json
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.domain.audit_record import AuditRecord
from app.persistence.models import AuditRecordModel


class AuditRepository:
    """Repository for AuditRecord persistence."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_all(
        self, limit: int = 100, offset: int = 0, entity: str | None = None
    ) -> list[AuditRecord]:
        query = self._db.query(AuditRecordModel).order_by(
            AuditRecordModel.id.desc()
        )
        if entity:
            query = query.filter_by(target_entity=entity)
        rows = query.offset(offset).limit(limit).all()
        return [self._to_domain(r) for r in rows]

    def get_by_id(self, record_id: int) -> AuditRecord | None:
        row = self._db.query(AuditRecordModel).filter_by(id=record_id).first()
        return self._to_domain(row) if row else None

    def create(self, record: AuditRecord) -> AuditRecord:
        row = AuditRecordModel(
            actor=record.actor,
            action_type=record.action_type,
            target_entity=record.target_entity,
            target_id=record.target_id,
            timestamp=record.timestamp or datetime.now(timezone.utc),
            before_state_json=json.dumps(record.before_state)
            if record.before_state
            else None,
            after_state_json=json.dumps(record.after_state)
            if record.after_state
            else None,
            reason=record.reason,
        )
        self._db.add(row)
        self._db.commit()
        self._db.refresh(row)
        return self._to_domain(row)

    def count(self, entity: str | None = None) -> int:
        query = self._db.query(AuditRecordModel)
        if entity:
            query = query.filter_by(target_entity=entity)
        return query.count()

    @staticmethod
    def _to_domain(row: AuditRecordModel) -> AuditRecord:
        return AuditRecord(
            id=row.id,
            actor=row.actor,
            action_type=row.action_type,
            target_entity=row.target_entity,
            target_id=row.target_id,
            timestamp=row.timestamp,
            before_state=json.loads(row.before_state_json)
            if row.before_state_json
            else None,
            after_state=json.loads(row.after_state_json)
            if row.after_state_json
            else None,
            reason=row.reason,
        )
