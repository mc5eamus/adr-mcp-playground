from pydantic import BaseModel, Field

from app.domain.enums import PlateFormatType


class PlateTemplateCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    format_type: PlateFormatType
    row_count: int = Field(gt=0)
    column_count: int = Field(gt=0)
    well_naming_scheme: str = Field(default="alphanumeric")
    max_volume_per_well_ul: float = Field(gt=0)
    metadata: dict | None = None


class PlateTemplateUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    format_type: PlateFormatType
    row_count: int = Field(gt=0)
    column_count: int = Field(gt=0)
    well_naming_scheme: str = Field(default="alphanumeric")
    max_volume_per_well_ul: float = Field(gt=0)
    metadata: dict | None = None


class PlateTemplateResponse(BaseModel):
    id: int
    name: str
    format_type: PlateFormatType
    row_count: int
    column_count: int
    well_naming_scheme: str
    max_volume_per_well_ul: float
    metadata: dict | None = None
