from pydantic import BaseModel, Field


class TransferStep(BaseModel):
    """Domain model for a single liquid transfer operation within a protocol."""

    step_number: int = Field(ge=1)
    source_plate: str = Field(min_length=1)
    source_well: str = Field(min_length=2, max_length=3)
    target_plate: str = Field(min_length=1)
    target_well: str = Field(min_length=2, max_length=3)
    liquid_type: str = Field(default="aqueous")
    requested_volume_ul: float = Field(gt=0)
    aspirate_speed: float | None = None
    dispense_speed: float | None = None
    mix_before: bool = False
    mix_after: bool = False
    tip_strategy: str = Field(default="new_tip")

    model_config = {"from_attributes": True}
