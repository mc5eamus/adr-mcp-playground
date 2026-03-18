from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.audit_service import AuditService

router = APIRouter(prefix="/api/audit", tags=["Audit"])


def _get_service(db: Session = Depends(get_db)) -> AuditService:
    return AuditService(db)


class AuditRecordResponse(BaseModel):
    id: int
    actor: str
    action_type: str
    target_entity: str
    target_id: str
    timestamp: datetime | None
    before_state: dict | None
    after_state: dict | None
    reason: str | None


class AuditListResponse(BaseModel):
    items: list[AuditRecordResponse]
    total: int
    limit: int
    offset: int


@router.get("/", response_model=AuditListResponse)
def list_audit_records(
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
    entity: str | None = Query(default=None),
    service: AuditService = Depends(_get_service),
):
    items = service.get_all(limit=limit, offset=offset, entity=entity)
    total = service.count(entity=entity)
    return AuditListResponse(items=items, total=total, limit=limit, offset=offset)


@router.get("/{record_id}", response_model=AuditRecordResponse)
def get_audit_record(
    record_id: int, service: AuditService = Depends(_get_service)
):
    result = service.get_by_id(record_id)
    if not result:
        raise HTTPException(status_code=404, detail="Audit record not found")
    return result
