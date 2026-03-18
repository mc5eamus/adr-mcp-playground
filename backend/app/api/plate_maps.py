from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.plate_map_io import (
    export_plate_map_csv,
    export_plate_map_json,
    import_plate_map_csv,
    import_plate_map_json,
)
from app.services.well_assignment_service import WellAssignmentService

router = APIRouter(prefix="/api/plate-maps", tags=["Plate Maps"])


@router.get("/{plate_instance_id}/export")
def export_plate_map(
    plate_instance_id: int,
    format: str = Query(default="csv", pattern="^(csv|json)$"),
    db: Session = Depends(get_db),
):
    service = WellAssignmentService(db)
    wells = service.get_wells_by_plate(plate_instance_id)

    if format == "json":
        content = export_plate_map_json(wells)
        return PlainTextResponse(content, media_type="application/json")
    else:
        content = export_plate_map_csv(wells)
        return PlainTextResponse(
            content,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=plate_{plate_instance_id}.csv"},
        )


@router.post("/{plate_instance_id}/import")
async def import_plate_map(
    plate_instance_id: int,
    file: UploadFile = File(...),
    plate_format: str = Query(default="96"),
    db: Session = Depends(get_db),
):
    content = (await file.read()).decode("utf-8")
    filename = file.filename or ""

    try:
        if filename.endswith(".json"):
            wells = import_plate_map_json(content, plate_instance_id, plate_format)
        else:
            wells = import_plate_map_csv(content, plate_instance_id, plate_format)
    except (ValueError, KeyError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    # Persist the imported wells
    service = WellAssignmentService(db)
    for w in wells:
        if w.contents and w.assigned_sample_or_reagent:
            if w.contents == "sample":
                service.assign_sample(plate_instance_id, w.well_id, w.assigned_sample_or_reagent, w.expected_volume_ul)
            elif w.contents == "reagent":
                service.assign_reagent(plate_instance_id, w.well_id, w.assigned_sample_or_reagent, w.expected_volume_ul)
            elif w.contents == "control":
                service.assign_control(plate_instance_id, w.well_id, w.assigned_sample_or_reagent, w.expected_volume_ul)

    return {"imported": len(wells), "plate_instance_id": plate_instance_id}
