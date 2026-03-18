from pydantic import BaseModel, Field

from app.domain.enums import ApprovalState


class ProtocolCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str = Field(default="")
    supported_plate_formats: list[str] = Field(default_factory=list)
    liquid_classes: list[str] = Field(default_factory=list)
    validation_rules: dict | None = None
    step_definitions: list[dict] = Field(default_factory=list)


class ProtocolUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str = Field(default="")
    supported_plate_formats: list[str] = Field(default_factory=list)
    liquid_classes: list[str] = Field(default_factory=list)
    validation_rules: dict | None = None
    step_definitions: list[dict] = Field(default_factory=list)


class ProtocolApprovalTransition(BaseModel):
    approval_state: ApprovalState


class ProtocolResponse(BaseModel):
    id: int
    name: str
    version: int
    description: str
    supported_plate_formats: list[str]
    liquid_classes: list[str]
    validation_rules: dict | None = None
    step_definitions: list[dict]
    approval_state: ApprovalState
