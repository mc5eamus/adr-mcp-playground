"""Device factory — selects the device implementation at runtime.

Follows the factory + protocol pattern from ADR-001 / ADR-011.
"""

from app.device.protocol import DeviceProtocol
from app.device.simulated_device import SimulatedDevice

_DEVICE_BACKENDS: dict[str, type] = {
    "simulated": SimulatedDevice,
}


def create_device(
    backend: str = "simulated",
    **kwargs,
) -> DeviceProtocol:
    """Instantiate a device implementation by name.

    Args:
        backend: The device backend to use (currently only "simulated").
        **kwargs: Passed to the device constructor.

    Returns:
        An object satisfying DeviceProtocol.
    """
    device_cls = _DEVICE_BACKENDS.get(backend)
    if device_cls is None:
        msg = f"Unknown device backend: {backend!r}. Available: {list(_DEVICE_BACKENDS)}"
        raise ValueError(msg)
    return device_cls(**kwargs)
