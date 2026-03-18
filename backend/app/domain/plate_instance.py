from pydantic import BaseModel, Field

from app.domain.enums import PlateRole


class PlateInstance(BaseModel):
    """Domain model for a physical plate registered in the system."""

    id: int | None = None
    template_id: int
    barcode: str | None = None
    label: str | None = None
    plate_role: PlateRole
    loaded_position: int | None = None
    current_state: str = Field(default="available")

    model_config = {"from_attributes": True}
