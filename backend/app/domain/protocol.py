from pydantic import BaseModel, Field

from app.domain.enums import ApprovalState


class Protocol(BaseModel):
    """Domain model for a liquid-handling protocol."""

    id: int | None = None
    name: str = Field(min_length=1, max_length=200)
    version: int = Field(default=1, ge=1)
    description: str = Field(default="")
    supported_plate_formats: list[str] = Field(default_factory=list)
    liquid_classes: list[str] = Field(default_factory=list)
    validation_rules: dict | None = None
    step_definitions: list[dict] = Field(default_factory=list)
    approval_state: ApprovalState = ApprovalState.DRAFT

    model_config = {"from_attributes": True}
