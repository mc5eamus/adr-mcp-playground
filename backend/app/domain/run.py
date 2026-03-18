from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.enums import RunStatus


class Run(BaseModel):
    """Domain model for a dispensing run."""

    id: int | None = None
    protocol_id: int
    operator: str = Field(default="", max_length=200)
    assigned_device_id: int | None = None
    plate_assignments: list[dict] = Field(default_factory=list)
    position_mapping: dict = Field(default_factory=dict)
    transfer_plan: list[dict] = Field(default_factory=list)
    status: RunStatus = RunStatus.IDLE
    created_at: datetime | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    execution_log: list[dict] = Field(default_factory=list)
    summary_result: dict | None = None

    model_config = {"from_attributes": True}
