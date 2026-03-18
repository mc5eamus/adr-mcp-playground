"""Domain error types — ADR-009 (Error suffix convention).

All custom exceptions for device, transfer, and well-level errors.
"""


class DeviceError(Exception):
    """Raised when a device operation fails."""

    def __init__(self, message: str, device_name: str = "") -> None:
        self.device_name = device_name
        super().__init__(message)


class TransferError(Exception):
    """Raised when a liquid transfer operation fails."""

    def __init__(
        self,
        message: str,
        step_number: int = 0,
        source_well: str = "",
        target_well: str = "",
    ) -> None:
        self.step_number = step_number
        self.source_well = source_well
        self.target_well = target_well
        super().__init__(message)


class WellError(Exception):
    """Raised when a well-specific operation fails."""

    def __init__(self, message: str, well_id: str = "") -> None:
        self.well_id = well_id
        super().__init__(message)


class CalibrationError(Exception):
    """Raised when device calibration is invalid or missing."""

    def __init__(self, message: str, device_name: str = "") -> None:
        self.device_name = device_name
        super().__init__(message)


class PlateNotFoundError(Exception):
    """Raised when a referenced plate cannot be found."""

    def __init__(self, message: str, plate_id: str = "") -> None:
        self.plate_id = plate_id
        super().__init__(message)
