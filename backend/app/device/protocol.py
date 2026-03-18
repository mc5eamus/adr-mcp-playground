"""Device abstraction protocol — ADR-009 (Protocol suffix convention).

Defines the structural interface that all liquid dispenser implementations
must satisfy, whether simulated or backed by real hardware.
"""

from typing import Protocol, runtime_checkable

from app.domain.enums import DeviceStatus


@runtime_checkable
class DeviceProtocol(Protocol):
    """Structural interface for a liquid dispenser device."""

    def connect(self) -> None:
        """Establish connection to the device."""
        ...

    def disconnect(self) -> None:
        """Close device connection."""
        ...

    def is_connected(self) -> bool:
        """Return True if the device connection is active."""
        ...

    def get_status(self) -> DeviceStatus:
        """Return the current operational status."""
        ...

    def move_to_well(self, well_id: str) -> None:
        """Move the dispensing head to the specified well position."""
        ...

    def aspirate(self, well_id: str, volume_ul: float, speed: float | None = None) -> float:
        """Aspirate liquid from a well. Returns the actual volume aspirated."""
        ...

    def dispense(self, well_id: str, volume_ul: float, speed: float | None = None) -> float:
        """Dispense liquid into a well. Returns the actual volume dispensed."""
        ...
