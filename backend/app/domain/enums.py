import enum


class PlateRole(str, enum.Enum):
    """Role a plate instance plays in a run."""

    SOURCE = "source"
    TARGET = "target"
    REAGENT = "reagent"
    WASTE = "waste"
    CONTROL = "control"


class WellStatus(str, enum.Enum):
    """Current status of a well."""

    EMPTY = "empty"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class WellFlag(str, enum.Enum):
    """Flags that can be applied to a well."""

    RESERVED = "reserved"
    INVALID = "invalid"
    COMPLETED = "completed"
    CONTAMINATED_RISK = "contaminated_risk"


class DeviceStatus(str, enum.Enum):
    """Operational status of a device."""

    OFFLINE = "offline"
    IDLE = "idle"
    BUSY = "busy"
    ERROR = "error"
    MAINTENANCE = "maintenance"


class ConnectivityState(str, enum.Enum):
    """Network connectivity state of a device."""

    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    UNKNOWN = "unknown"


class CalibrationStatus(str, enum.Enum):
    """Calibration status of a device."""

    CALIBRATED = "calibrated"
    NEEDS_CALIBRATION = "needs_calibration"
    UNCALIBRATED = "uncalibrated"


class PlateFormatType(str, enum.Enum):
    """Standard plate format types."""

    WELL_96 = "96"
    WELL_384 = "384"


class ApprovalState(str, enum.Enum):
    """Protocol approval workflow states."""

    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class RunStatus(str, enum.Enum):
    """Status of a run through its lifecycle."""

    IDLE = "idle"
    VALIDATING = "validating"
    READY = "ready"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
