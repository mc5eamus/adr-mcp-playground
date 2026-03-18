from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.schemas.run import (
    RunAssignDevice,
    RunAssignPlates,
    RunCreate,
    RunResponse,
)
from app.database import get_db
from app.domain.run import Run
from app.services.run_service import RunService
from app.services.transfer_plan_builder import build_transfer_plan
from app.services.validation.transfer_validator import validate_transfer_plan

router = APIRouter(prefix="/api/runs", tags=["Runs"])


def _get_service(db: Session = Depends(get_db)) -> RunService:
    return RunService(db)


@router.get("/", response_model=list[RunResponse])
def list_runs(service: RunService = Depends(_get_service)):
    return service.get_all()


@router.get("/{run_id}", response_model=RunResponse)
def get_run(run_id: int, service: RunService = Depends(_get_service)):
    result = service.get_by_id(run_id)
    if not result:
        raise HTTPException(status_code=404, detail="Run not found")
    return result


@router.post("/", response_model=RunResponse, status_code=201)
def create_run(body: RunCreate, service: RunService = Depends(_get_service)):
    run = Run(**body.model_dump())
    return service.create_run(run)


@router.put("/{run_id}/plates", response_model=RunResponse)
def assign_plates(
    run_id: int,
    body: RunAssignPlates,
    service: RunService = Depends(_get_service),
):
    result = service.assign_plates(
        run_id, body.plate_assignments, body.position_mapping
    )
    if not result:
        raise HTTPException(status_code=404, detail="Run not found")
    return result


@router.put("/{run_id}/device", response_model=RunResponse)
def assign_device(
    run_id: int,
    body: RunAssignDevice,
    service: RunService = Depends(_get_service),
):
    result = service.assign_device(run_id, body.device_id)
    if not result:
        raise HTTPException(status_code=404, detail="Run not found")
    return result


class ValidateRequest(BaseModel):
    source_plate_format: str = "96"
    target_plate_format: str = "96"
    max_volume_per_well_ul: float = 200.0
    min_volume_ul: float = 0.1
    reserved_wells: list[str] = []
    require_control_wells: bool = False
    control_wells: list[str] = []


class ValidationErrorResponse(BaseModel):
    code: str
    message: str
    well_reference: str | None = None
    step_number: int | None = None


class ValidateResponse(BaseModel):
    is_valid: bool
    errors: list[ValidationErrorResponse]


@router.post("/{run_id}/validate", response_model=ValidateResponse)
def validate_run(
    run_id: int,
    body: ValidateRequest,
    service: RunService = Depends(_get_service),
):
    """Validate the transfer plan for a run."""
    run = service.get_by_id(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    # Build transfer steps from the protocol's step definitions stored on the run
    # (or from the run's transfer_plan if already built)
    from app.services.protocol_service import ProtocolService

    db = next(get_db())
    try:
        protocol_svc = ProtocolService(db)
        protocol = protocol_svc.get_by_id(run.protocol_id)
        if not protocol:
            raise HTTPException(status_code=404, detail="Protocol not found")

        steps = build_transfer_plan(
            protocol.step_definitions,
            source_plate_format=body.source_plate_format,
            target_plate_format=body.target_plate_format,
        )
    finally:
        db.close()

    result = validate_transfer_plan(
        steps,
        source_plate_format=body.source_plate_format,
        target_plate_format=body.target_plate_format,
        max_volume_per_well_ul=body.max_volume_per_well_ul,
        min_volume_ul=body.min_volume_ul,
        reserved_wells=set(body.reserved_wells),
        require_control_wells=body.require_control_wells,
        control_wells=set(body.control_wells),
    )

    return ValidateResponse(
        is_valid=result.is_valid,
        errors=[
            ValidationErrorResponse(
                code=e.code,
                message=e.message,
                well_reference=e.well_reference,
                step_number=e.step_number,
            )
            for e in result.errors
        ],
    )


class ExecuteRequest(BaseModel):
    continue_on_error: bool = False
    source_plate_format: str = "96"
    target_plate_format: str = "96"


@router.post("/{run_id}/execute", response_model=dict)
def execute_run(
    run_id: int,
    body: ExecuteRequest,
    background_tasks: BackgroundTasks,
    service: RunService = Depends(_get_service),
):
    """Start run execution in the background. Events streamed via WebSocket."""
    run = service.get_by_id(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    from app.services.protocol_service import ProtocolService

    db = next(get_db())
    try:
        protocol_svc = ProtocolService(db)
        protocol = protocol_svc.get_by_id(run.protocol_id)
        if not protocol:
            raise HTTPException(status_code=404, detail="Protocol not found")

        steps = build_transfer_plan(
            protocol.step_definitions,
            source_plate_format=body.source_plate_format,
            target_plate_format=body.target_plate_format,
        )
    finally:
        db.close()

    background_tasks.add_task(
        _run_execution_task, run_id, steps, body.continue_on_error
    )
    return {"status": "started", "run_id": run_id, "total_steps": len(steps)}


def _run_execution_task(
    run_id: int,
    steps: list,
    continue_on_error: bool,
) -> None:
    """Background task that executes the run with SimulatedDevice."""
    from app.device.factory import create_device
    from app.events.event_bus import event_bus
    from app.events.run_events import (
        RunErrorEvent,
        RunStatusEvent,
        RunStepEvent,
        WellUpdateEvent,
    )
    from app.services.run_orchestrator import RunOrchestrator

    device = create_device("simulated", aspirate_delay_s=0.05, dispense_delay_s=0.05)

    def on_step_started(step_num: int) -> None:
        event_bus.publish_sync(run_id, RunStepEvent(run_id=run_id, event_type="step_started", step_number=step_num))

    def on_step_completed(step_num: int) -> None:
        event_bus.publish_sync(run_id, RunStepEvent(run_id=run_id, event_type="step_completed", step_number=step_num))

    def on_well_updated(well_id: str, status: str) -> None:
        event_bus.publish_sync(run_id, WellUpdateEvent(run_id=run_id, well_id=well_id, status=status))

    def on_error(error_info: dict) -> None:
        event_bus.publish_sync(
            run_id,
            RunErrorEvent(
                run_id=run_id,
                step_number=error_info.get("step_number", 0),
                well_id=error_info.get("target_well", ""),
                message=error_info.get("error", "Unknown error"),
            ),
        )

    orch = RunOrchestrator(
        device,
        steps,
        on_step_started=on_step_started,
        on_step_completed=on_step_completed,
        on_well_updated=on_well_updated,
        on_error=on_error,
    )

    # Emit initial status
    event_bus.publish_sync(
        run_id,
        RunStatusEvent(
            run_id=run_id, status="running", total_steps=len(steps)
        ),
    )

    orch.validate_and_prepare()
    final_status = orch.execute(continue_on_error=continue_on_error)

    # Emit final status
    event_bus.publish_sync(
        run_id,
        RunStatusEvent(
            run_id=run_id,
            status=final_status.value,
            completed_steps=len(orch.completed_steps),
            total_steps=len(steps),
        ),
    )
