import json

from sqlalchemy.orm import Session

from app.domain.protocol import Protocol
from app.persistence.models import ProtocolModel


class ProtocolRepository:
    """Repository for Protocol persistence operations."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_all(self) -> list[Protocol]:
        rows = self._db.query(ProtocolModel).all()
        return [self._to_domain(r) for r in rows]

    def get_by_id(self, protocol_id: int) -> Protocol | None:
        row = self._db.query(ProtocolModel).filter_by(id=protocol_id).first()
        return self._to_domain(row) if row else None

    def create(self, protocol: Protocol) -> Protocol:
        row = ProtocolModel(
            name=protocol.name,
            version=protocol.version,
            description=protocol.description,
            supported_plate_formats_json=json.dumps(protocol.supported_plate_formats),
            liquid_classes_json=json.dumps(protocol.liquid_classes),
            validation_rules_json=json.dumps(protocol.validation_rules)
            if protocol.validation_rules
            else None,
            step_definitions_json=json.dumps(protocol.step_definitions),
            approval_state=protocol.approval_state,
        )
        self._db.add(row)
        self._db.commit()
        self._db.refresh(row)
        return self._to_domain(row)

    def update(self, protocol_id: int, protocol: Protocol) -> Protocol | None:
        row = self._db.query(ProtocolModel).filter_by(id=protocol_id).first()
        if not row:
            return None
        row.name = protocol.name
        row.version = protocol.version
        row.description = protocol.description
        row.supported_plate_formats_json = json.dumps(protocol.supported_plate_formats)
        row.liquid_classes_json = json.dumps(protocol.liquid_classes)
        row.validation_rules_json = (
            json.dumps(protocol.validation_rules)
            if protocol.validation_rules
            else None
        )
        row.step_definitions_json = json.dumps(protocol.step_definitions)
        row.approval_state = protocol.approval_state
        self._db.commit()
        self._db.refresh(row)
        return self._to_domain(row)

    def delete(self, protocol_id: int) -> bool:
        row = self._db.query(ProtocolModel).filter_by(id=protocol_id).first()
        if not row:
            return False
        self._db.delete(row)
        self._db.commit()
        return True

    @staticmethod
    def _to_domain(row: ProtocolModel) -> Protocol:
        return Protocol(
            id=row.id,
            name=row.name,
            version=row.version,
            description=row.description,
            supported_plate_formats=json.loads(row.supported_plate_formats_json),
            liquid_classes=json.loads(row.liquid_classes_json),
            validation_rules=json.loads(row.validation_rules_json)
            if row.validation_rules_json
            else None,
            step_definitions=json.loads(row.step_definitions_json),
            approval_state=row.approval_state,
        )
