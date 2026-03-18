import logging

from sqlalchemy.orm import Session

from app.domain.audit_record import AuditRecord
from app.persistence.repositories.audit_repository import AuditRepository

logger = logging.getLogger(__name__)


class AuditService:
    """Business logic for recording and querying audit entries."""

    def __init__(self, db: Session) -> None:
        self._repo = AuditRepository(db)

    def record_audit(
        self,
        actor: str,
        action_type: str,
        target_entity: str,
        target_id: str,
        before_state: dict | None = None,
        after_state: dict | None = None,
        reason: str | None = None,
    ) -> AuditRecord:
        logger.info(
            "Audit: %s performed %s on %s/%s",
            actor,
            action_type,
            target_entity,
            target_id,
            extra={
                "actor": actor,
                "action_type": action_type,
                "target_entity": target_entity,
                "target_id": str(target_id),
            },
        )
        record = AuditRecord(
            actor=actor,
            action_type=action_type,
            target_entity=target_entity,
            target_id=str(target_id),
            before_state=before_state,
            after_state=after_state,
            reason=reason,
        )
        return self._repo.create(record)

    def get_all(
        self,
        limit: int = 100,
        offset: int = 0,
        entity: str | None = None,
    ) -> list[AuditRecord]:
        return self._repo.get_all(limit=limit, offset=offset, entity=entity)

    def get_by_id(self, record_id: int) -> AuditRecord | None:
        return self._repo.get_by_id(record_id)

    def count(self, entity: str | None = None) -> int:
        return self._repo.count(entity=entity)
