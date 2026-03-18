from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.enums import RunStatus


class RunCreate(BaseModel):
    protocol_id: int
    operator: str = Field(default="", max_length=200)
    assigned_device_id: int | None = None


class RunAssignPlates(BaseModel):
    plate_assignments: list[dict] = Field(default_factory=list)
    position_mapping: dict = Field(default_factory=dict)


class RunAssignDevice(BaseModel):
    device_id: int


class RunResponse(BaseModel):
    id: int
    protocol_id: int
    operator: str
    assigned_device_id: int | None
    plate_assignments: list[dict]
    position_mapping: dict
    transfer_plan: list[dict]
    status: RunStatus
    created_at: datetime | None
    started_at: datetime | None
    completed_at: datetime | None
    execution_log: list[dict]
    summary_result: dict | None
