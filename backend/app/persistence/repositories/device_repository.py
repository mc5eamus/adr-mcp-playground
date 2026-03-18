import json
from datetime import datetime

from sqlalchemy.orm import Session

from app.domain.device import Device
from app.persistence.models import DeviceModel


class DeviceRepository:
    """Repository for Device persistence operations."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_all(self) -> list[Device]:
        rows = self._db.query(DeviceModel).all()
        return [self._to_domain(r) for r in rows]

    def get_by_id(self, device_id: int) -> Device | None:
        row = self._db.query(DeviceModel).filter_by(id=device_id).first()
        return self._to_domain(row) if row else None

    def create(self, device: Device) -> Device:
        row = DeviceModel(
            name=device.name,
            model=device.model,
            firmware_version=device.firmware_version,
            status=device.status,
            connectivity_state=device.connectivity_state,
            calibration_status=device.calibration_status,
            supported_plate_formats_json=json.dumps(device.supported_plate_formats),
            min_volume_ul=device.min_volume_ul,
            max_volume_ul=device.max_volume_ul,
            last_heartbeat=device.last_heartbeat,
        )
        self._db.add(row)
        self._db.commit()
        self._db.refresh(row)
        return self._to_domain(row)

    def update(self, device_id: int, device: Device) -> Device | None:
        row = self._db.query(DeviceModel).filter_by(id=device_id).first()
        if not row:
            return None
        row.name = device.name
        row.model = device.model
        row.firmware_version = device.firmware_version
        row.status = device.status
        row.connectivity_state = device.connectivity_state
        row.calibration_status = device.calibration_status
        row.supported_plate_formats_json = json.dumps(device.supported_plate_formats)
        row.min_volume_ul = device.min_volume_ul
        row.max_volume_ul = device.max_volume_ul
        row.last_heartbeat = device.last_heartbeat
        self._db.commit()
        self._db.refresh(row)
        return self._to_domain(row)

    @staticmethod
    def _to_domain(row: DeviceModel) -> Device:
        return Device(
            id=row.id,
            name=row.name,
            model=row.model,
            firmware_version=row.firmware_version,
            status=row.status,
            connectivity_state=row.connectivity_state,
            calibration_status=row.calibration_status,
            supported_plate_formats=json.loads(row.supported_plate_formats_json),
            min_volume_ul=row.min_volume_ul,
            max_volume_ul=row.max_volume_ul,
            last_heartbeat=row.last_heartbeat,
        )
