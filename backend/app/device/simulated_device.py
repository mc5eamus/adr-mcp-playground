"""Simulated liquid dispenser — no hardware required.

Implements DeviceProtocol with configurable timing and optional
random error injection for testing error-handling paths.
"""

import random
import time

from app.domain.enums import DeviceStatus


class SimulatedDevice:
    """A software-only dispenser for development and testing."""

    def __init__(
        self,
        *,
        name: str = "SimulatedDevice",
        aspirate_delay_s: float = 0.0,
        dispense_delay_s: float = 0.0,
        move_delay_s: float = 0.0,
        error_rate: float = 0.0,
    ) -> None:
        self._name = name
        self._aspirate_delay_s = aspirate_delay_s
        self._dispense_delay_s = dispense_delay_s
        self._move_delay_s = move_delay_s
        self._error_rate = max(0.0, min(error_rate, 1.0))
        self._connected = False
        self._status = DeviceStatus.OFFLINE
        self._current_well: str | None = None

    # --- DeviceProtocol methods ---

    def connect(self) -> None:
        self._connected = True
        self._status = DeviceStatus.IDLE

    def disconnect(self) -> None:
        self._connected = False
        self._status = DeviceStatus.OFFLINE
        self._current_well = None

    def is_connected(self) -> bool:
        return self._connected

    def get_status(self) -> DeviceStatus:
        return self._status

    def move_to_well(self, well_id: str) -> None:
        self._require_connected()
        self._maybe_inject_error("move_to_well", well_id)
        if self._move_delay_s > 0:
            time.sleep(self._move_delay_s)
        self._current_well = well_id

    def aspirate(
        self, well_id: str, volume_ul: float, speed: float | None = None
    ) -> float:
        self._require_connected()
        self._maybe_inject_error("aspirate", well_id)
        self.move_to_well(well_id)
        self._status = DeviceStatus.BUSY
        if self._aspirate_delay_s > 0:
            time.sleep(self._aspirate_delay_s)
        self._status = DeviceStatus.IDLE
        return volume_ul  # simulated: always aspirates exact volume

    def dispense(
        self, well_id: str, volume_ul: float, speed: float | None = None
    ) -> float:
        self._require_connected()
        self._maybe_inject_error("dispense", well_id)
        self.move_to_well(well_id)
        self._status = DeviceStatus.BUSY
        if self._dispense_delay_s > 0:
            time.sleep(self._dispense_delay_s)
        self._status = DeviceStatus.IDLE
        return volume_ul  # simulated: always dispenses exact volume

    # --- Internal helpers ---

    def _require_connected(self) -> None:
        if not self._connected:
            msg = f"Device '{self._name}' is not connected"
            raise RuntimeError(msg)

    def _maybe_inject_error(self, operation: str, well_id: str) -> None:
        if self._error_rate > 0 and random.random() < self._error_rate:
            msg = f"Simulated {operation} error at well {well_id}"
            raise RuntimeError(msg)
