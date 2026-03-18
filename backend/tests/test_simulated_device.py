import pytest

from app.device.factory import create_device
from app.device.protocol import DeviceProtocol
from app.device.simulated_device import SimulatedDevice
from app.domain.enums import DeviceStatus


class TestSimulatedDevice:
    def test_initial_state(self):
        dev = SimulatedDevice()
        assert dev.is_connected() is False
        assert dev.get_status() == DeviceStatus.OFFLINE

    def test_connect_disconnect(self):
        dev = SimulatedDevice()
        dev.connect()
        assert dev.is_connected() is True
        assert dev.get_status() == DeviceStatus.IDLE

        dev.disconnect()
        assert dev.is_connected() is False
        assert dev.get_status() == DeviceStatus.OFFLINE

    def test_aspirate_requires_connection(self):
        dev = SimulatedDevice()
        with pytest.raises(RuntimeError, match="not connected"):
            dev.aspirate("A01", 100.0)

    def test_dispense_requires_connection(self):
        dev = SimulatedDevice()
        with pytest.raises(RuntimeError, match="not connected"):
            dev.dispense("A01", 100.0)

    def test_move_to_well_requires_connection(self):
        dev = SimulatedDevice()
        with pytest.raises(RuntimeError, match="not connected"):
            dev.move_to_well("A01")

    def test_aspirate_returns_volume(self):
        dev = SimulatedDevice()
        dev.connect()
        vol = dev.aspirate("A01", 50.0)
        assert vol == 50.0
        assert dev.get_status() == DeviceStatus.IDLE

    def test_dispense_returns_volume(self):
        dev = SimulatedDevice()
        dev.connect()
        vol = dev.dispense("B05", 75.5)
        assert vol == 75.5
        assert dev.get_status() == DeviceStatus.IDLE

    def test_full_aspirate_dispense_cycle(self):
        dev = SimulatedDevice()
        dev.connect()
        aspirated = dev.aspirate("A01", 100.0)
        dispensed = dev.dispense("B01", 100.0)
        assert aspirated == 100.0
        assert dispensed == 100.0
        assert dev.get_status() == DeviceStatus.IDLE

    def test_move_to_well_updates_position(self):
        dev = SimulatedDevice()
        dev.connect()
        dev.move_to_well("C03")
        assert dev._current_well == "C03"

    def test_error_injection(self):
        dev = SimulatedDevice(error_rate=1.0)  # always error
        dev.connect()
        with pytest.raises(RuntimeError, match="Simulated"):
            dev.aspirate("A01", 50.0)

    def test_no_error_at_zero_rate(self):
        dev = SimulatedDevice(error_rate=0.0)
        dev.connect()
        # Should not raise
        dev.aspirate("A01", 50.0)
        dev.dispense("B01", 50.0)


class TestDeviceProtocolConformance:
    def test_simulated_device_satisfies_protocol(self):
        dev = SimulatedDevice()
        assert isinstance(dev, DeviceProtocol)


class TestDeviceFactory:
    def test_create_simulated(self):
        dev = create_device("simulated", name="TestDev")
        assert isinstance(dev, SimulatedDevice)
        assert isinstance(dev, DeviceProtocol)

    def test_create_unknown_raises(self):
        with pytest.raises(ValueError, match="Unknown device backend"):
            create_device("nonexistent")

    def test_factory_kwargs_forwarded(self):
        dev = create_device("simulated", name="Custom", aspirate_delay_s=0.01)
        assert dev._name == "Custom"
        assert dev._aspirate_delay_s == 0.01
