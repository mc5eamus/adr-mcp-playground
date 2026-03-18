from pydantic import BaseModel, Field

from app.domain.enums import WellStatus


class Well(BaseModel):
    """Domain model for a single well in a plate instance."""

    id: int | None = None
    plate_instance_id: int
    well_id: str = Field(min_length=2, max_length=4)  # e.g. "A01", "P24"
    row: int = Field(ge=0)
    column: int = Field(ge=0)
    contents: str | None = None
    assigned_sample_or_reagent: str | None = None
    expected_volume_ul: float | None = None
    current_volume_ul: float | None = None
    status: WellStatus = WellStatus.EMPTY
    flags: list[str] = Field(default_factory=list)

    model_config = {"from_attributes": True}
