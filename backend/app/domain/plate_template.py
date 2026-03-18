from pydantic import BaseModel, Field

from app.domain.enums import PlateFormatType


class PlateTemplate(BaseModel):
    """Domain model for a plate labware definition."""

    id: int | None = None
    name: str = Field(min_length=1, max_length=200)
    format_type: PlateFormatType
    row_count: int = Field(gt=0)
    column_count: int = Field(gt=0)
    well_naming_scheme: str = Field(default="alphanumeric")
    max_volume_per_well_ul: float = Field(gt=0)
    metadata: dict | None = None

    model_config = {"from_attributes": True}
