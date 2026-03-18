from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.schemas.well import WellAssignment, WellResponse
from app.database import get_db
from app.services.well_assignment_service import WellAssignmentService

router = APIRouter(prefix="/api/plates/{plate_instance_id}/wells", tags=["Wells"])


def _get_service(db: Session = Depends(get_db)) -> WellAssignmentService:
    return WellAssignmentService(db)


@router.get("/", response_model=list[WellResponse])
def get_wells_by_plate(
    plate_instance_id: int,
    service: WellAssignmentService = Depends(_get_service),
):
    return service.get_wells_by_plate(plate_instance_id)


@router.get("/{well_id}", response_model=WellResponse)
def get_well(
    plate_instance_id: int,
    well_id: str,
    service: WellAssignmentService = Depends(_get_service),
):
    result = service.get_well(plate_instance_id, well_id.upper())
    if not result:
        raise HTTPException(status_code=404, detail="Well not found")
    return result


@router.put("/{well_id}", response_model=WellResponse)
def assign_well(
    plate_instance_id: int,
    well_id: str,
    body: WellAssignment,
    service: WellAssignmentService = Depends(_get_service),
):
    well_id_upper = well_id.upper()
    if body.content_type == "sample":
        return service.assign_sample(plate_instance_id, well_id_upper, body.name, body.volume_ul)
    elif body.content_type == "reagent":
        return service.assign_reagent(plate_instance_id, well_id_upper, body.name, body.volume_ul)
    elif body.content_type == "control":
        return service.assign_control(plate_instance_id, well_id_upper, body.name, body.volume_ul)
    else:
        raise HTTPException(status_code=400, detail="Invalid content_type")


@router.delete("/{well_id}", response_model=WellResponse)
def clear_well(
    plate_instance_id: int,
    well_id: str,
    service: WellAssignmentService = Depends(_get_service),
):
    result = service.clear_well(plate_instance_id, well_id.upper())
    if not result:
        raise HTTPException(status_code=404, detail="Well not found")
    return result
