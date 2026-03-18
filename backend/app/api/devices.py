from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.schemas.device import DeviceCreate, DeviceResponse, DeviceUpdate
from app.database import get_db
from app.domain.device import Device
from app.persistence.repositories.device_repository import DeviceRepository

router = APIRouter(prefix="/api/devices", tags=["Devices"])


def _get_repo(db: Session = Depends(get_db)) -> DeviceRepository:
    return DeviceRepository(db)


@router.get("/", response_model=list[DeviceResponse])
def list_devices(repo: DeviceRepository = Depends(_get_repo)):
    return repo.get_all()


@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(device_id: int, repo: DeviceRepository = Depends(_get_repo)):
    result = repo.get_by_id(device_id)
    if not result:
        raise HTTPException(status_code=404, detail="Device not found")
    return result


@router.post("/", response_model=DeviceResponse, status_code=201)
def register_device(body: DeviceCreate, repo: DeviceRepository = Depends(_get_repo)):
    device = Device(**body.model_dump())
    return repo.create(device)


@router.put("/{device_id}", response_model=DeviceResponse)
def update_device(
    device_id: int,
    body: DeviceUpdate,
    repo: DeviceRepository = Depends(_get_repo),
):
    device = Device(**body.model_dump())
    result = repo.update(device_id, device)
    if not result:
        raise HTTPException(status_code=404, detail="Device not found")
    return result
