from datetime import datetime

from pydantic import BaseModel, Field


class AuditRecord(BaseModel):
    """Domain model for an audit trail entry."""

    id: int | None = None
    actor: str = Field(default="system", max_length=200)
    action_type: str = Field(max_length=50)  # create, update, delete
    target_entity: str = Field(max_length=100)  # plate_template, protocol, run, etc.
    target_id: str = Field(max_length=50)
    timestamp: datetime | None = None
    before_state: dict | None = None
    after_state: dict | None = None
    reason: str | None = None

    model_config = {"from_attributes": True}
