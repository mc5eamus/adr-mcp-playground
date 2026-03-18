from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.schemas.plate_template import (
    PlateTemplateCreate,
    PlateTemplateResponse,
    PlateTemplateUpdate,
)
from app.database import get_db
from app.domain.plate_template import PlateTemplate
from app.services.plate_template_service import PlateTemplateService

router = APIRouter(prefix="/api/plate-templates", tags=["Plate Templates"])


def _get_service(db: Session = Depends(get_db)) -> PlateTemplateService:
    return PlateTemplateService(db)


@router.get("/", response_model=list[PlateTemplateResponse])
def list_plate_templates(
    service: PlateTemplateService = Depends(_get_service),
):
    return service.get_all()


@router.get("/{template_id}", response_model=PlateTemplateResponse)
def get_plate_template(
    template_id: int,
    service: PlateTemplateService = Depends(_get_service),
):
    result = service.get_by_id(template_id)
    if not result:
        raise HTTPException(status_code=404, detail="Plate template not found")
    return result


@router.post("/", response_model=PlateTemplateResponse, status_code=201)
def create_plate_template(
    body: PlateTemplateCreate,
    service: PlateTemplateService = Depends(_get_service),
):
    template = PlateTemplate(**body.model_dump())
    return service.create(template)


@router.put("/{template_id}", response_model=PlateTemplateResponse)
def update_plate_template(
    template_id: int,
    body: PlateTemplateUpdate,
    service: PlateTemplateService = Depends(_get_service),
):
    template = PlateTemplate(**body.model_dump())
    result = service.update(template_id, template)
    if not result:
        raise HTTPException(status_code=404, detail="Plate template not found")
    return result


@router.delete("/{template_id}", status_code=204)
def delete_plate_template(
    template_id: int,
    service: PlateTemplateService = Depends(_get_service),
):
    deleted = service.delete(template_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Plate template not found")
