from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.enums import CalibrationStatus, ConnectivityState, DeviceStatus


class Device(BaseModel):
    """Domain model for a liquid dispenser device."""

    id: int | None = None
    name: str = Field(min_length=1, max_length=200)
    model: str = Field(max_length=200, default="")
    firmware_version: str = Field(max_length=50, default="")
    status: DeviceStatus = DeviceStatus.OFFLINE
    connectivity_state: ConnectivityState = ConnectivityState.DISCONNECTED
    calibration_status: CalibrationStatus = CalibrationStatus.UNCALIBRATED
    supported_plate_formats: list[str] = Field(default_factory=list)
    min_volume_ul: float = Field(default=0.1, ge=0)
    max_volume_ul: float = Field(default=1000.0, gt=0)
    last_heartbeat: datetime | None = None

    model_config = {"from_attributes": True}
