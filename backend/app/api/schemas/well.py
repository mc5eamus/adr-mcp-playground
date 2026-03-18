from pydantic import BaseModel, Field

from app.domain.enums import WellStatus


class WellAssignment(BaseModel):
    well_id: str = Field(min_length=2, max_length=3)
    content_type: str = Field(pattern="^(sample|reagent|control)$")
    name: str = Field(min_length=1, max_length=200)
    volume_ul: float | None = None


class WellResponse(BaseModel):
    id: int | None = None
    plate_instance_id: int
    well_id: str
    row: int
    column: int
    contents: str | None
    assigned_sample_or_reagent: str | None
    expected_volume_ul: float | None
    current_volume_ul: float | None
    status: WellStatus
    flags: list[str]
