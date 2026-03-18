from pydantic import BaseModel, Field


class TransferStepResponse(BaseModel):
    step_number: int
    source_plate: str
    source_well: str
    target_plate: str
    target_well: str
    liquid_type: str
    requested_volume_ul: float
    aspirate_speed: float | None = None
    dispense_speed: float | None = None
    mix_before: bool
    mix_after: bool
    tip_strategy: str
