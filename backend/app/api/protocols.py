from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.schemas.protocol import (
    ProtocolApprovalTransition,
    ProtocolCreate,
    ProtocolResponse,
    ProtocolUpdate,
)
from app.database import get_db
from app.domain.protocol import Protocol
from app.services.protocol_service import ProtocolService

router = APIRouter(prefix="/api/protocols", tags=["Protocols"])


def _get_service(db: Session = Depends(get_db)) -> ProtocolService:
    return ProtocolService(db)


@router.get("/", response_model=list[ProtocolResponse])
def list_protocols(service: ProtocolService = Depends(_get_service)):
    return service.get_all()


@router.get("/{protocol_id}", response_model=ProtocolResponse)
def get_protocol(
    protocol_id: int, service: ProtocolService = Depends(_get_service)
):
    result = service.get_by_id(protocol_id)
    if not result:
        raise HTTPException(status_code=404, detail="Protocol not found")
    return result


@router.post("/", response_model=ProtocolResponse, status_code=201)
def create_protocol(
    body: ProtocolCreate, service: ProtocolService = Depends(_get_service)
):
    protocol = Protocol(**body.model_dump())
    return service.create(protocol)


@router.put("/{protocol_id}", response_model=ProtocolResponse)
def update_protocol(
    protocol_id: int,
    body: ProtocolUpdate,
    service: ProtocolService = Depends(_get_service),
):
    protocol = Protocol(**body.model_dump())
    result = service.update(protocol_id, protocol)
    if not result:
        raise HTTPException(status_code=404, detail="Protocol not found")
    return result


@router.delete("/{protocol_id}", status_code=204)
def delete_protocol(
    protocol_id: int, service: ProtocolService = Depends(_get_service)
):
    deleted = service.delete(protocol_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Protocol not found")


@router.post(
    "/{protocol_id}/approval", response_model=ProtocolResponse
)
def transition_approval(
    protocol_id: int,
    body: ProtocolApprovalTransition,
    service: ProtocolService = Depends(_get_service),
):
    try:
        result = service.transition_approval(protocol_id, body.approval_state)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    if not result:
        raise HTTPException(status_code=404, detail="Protocol not found")
    return result
