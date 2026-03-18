from app.domain.enums import PlateFormatType, WellStatus
from app.domain.plate_template import PlateTemplate
from app.domain.well import Well


def test_plate_template_creation():
    template = PlateTemplate(
        name="Standard 96-well",
        format_type=PlateFormatType.WELL_96,
        row_count=8,
        column_count=12,
        max_volume_per_well_ul=200.0,
    )
    assert template.name == "Standard 96-well"
    assert template.format_type == PlateFormatType.WELL_96
    assert template.row_count == 8
    assert template.column_count == 12


def test_well_defaults():
    well = Well(
        plate_instance_id=1,
        well_id="A01",
        row=0,
        column=0,
    )
    assert well.status == WellStatus.EMPTY
    assert well.flags == []
    assert well.current_volume_ul is None
