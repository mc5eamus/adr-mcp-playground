"""Run event dataclasses for WebSocket broadcasting."""

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class RunStepEvent:
    """Emitted when a transfer step starts or completes."""

    run_id: int
    event_type: str  # "step_started" | "step_completed"
    step_number: int
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class WellUpdateEvent:
    """Emitted when a well's state changes during a run."""

    run_id: int
    event_type: str = "well_updated"
    well_id: str = ""
    status: str = ""  # "aspirated" | "dispensed" | "completed" | "failed"
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class RunStatusEvent:
    """Emitted when the overall run status changes."""

    run_id: int
    event_type: str = "run_status"
    status: str = ""  # RunStatus value
    completed_steps: int = 0
    total_steps: int = 0
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class RunErrorEvent:
    """Emitted when an error occurs during a run."""

    run_id: int
    event_type: str = "error"
    step_number: int = 0
    well_id: str = ""
    message: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
