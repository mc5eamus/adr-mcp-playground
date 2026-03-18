import json
from datetime import datetime

from sqlalchemy import DateTime, Enum, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.domain.enums import (
    ApprovalState,
    CalibrationStatus,
    ConnectivityState,
    DeviceStatus,
    PlateFormatType,
    PlateRole,
    RunStatus,
    WellStatus,
)


class PlateTemplateModel(Base):
    __tablename__ = "plate_templates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    format_type: Mapped[str] = mapped_column(Enum(PlateFormatType), nullable=False)
    row_count: Mapped[int] = mapped_column(Integer, nullable=False)
    column_count: Mapped[int] = mapped_column(Integer, nullable=False)
    well_naming_scheme: Mapped[str] = mapped_column(
        String(50), nullable=False, default="alphanumeric"
    )
    max_volume_per_well_ul: Mapped[float] = mapped_column(Float, nullable=False)
    metadata_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    @property
    def metadata_dict(self) -> dict | None:
        if self.metadata_json:
            return json.loads(self.metadata_json)
        return None

    @metadata_dict.setter
    def metadata_dict(self, value: dict | None) -> None:
        self.metadata_json = json.dumps(value) if value else None


class PlateInstanceModel(Base):
    __tablename__ = "plate_instances"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    template_id: Mapped[int] = mapped_column(Integer, nullable=False)
    barcode: Mapped[str | None] = mapped_column(String(200), nullable=True)
    label: Mapped[str | None] = mapped_column(String(200), nullable=True)
    plate_role: Mapped[str] = mapped_column(Enum(PlateRole), nullable=False)
    loaded_position: Mapped[int | None] = mapped_column(Integer, nullable=True)
    current_state: Mapped[str] = mapped_column(
        String(50), nullable=False, default="available"
    )


class WellModel(Base):
    __tablename__ = "wells"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    plate_instance_id: Mapped[int] = mapped_column(Integer, nullable=False)
    well_id: Mapped[str] = mapped_column(String(4), nullable=False)
    row: Mapped[int] = mapped_column(Integer, nullable=False)
    column: Mapped[int] = mapped_column(Integer, nullable=False)
    contents: Mapped[str | None] = mapped_column(Text, nullable=True)
    assigned_sample_or_reagent: Mapped[str | None] = mapped_column(
        String(200), nullable=True
    )
    expected_volume_ul: Mapped[float | None] = mapped_column(Float, nullable=True)
    current_volume_ul: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(
        Enum(WellStatus), nullable=False, default=WellStatus.EMPTY.value
    )
    flags_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")

    @property
    def flags(self) -> list[str]:
        return json.loads(self.flags_json)

    @flags.setter
    def flags(self, value: list[str]) -> None:
        self.flags_json = json.dumps(value)


class DeviceModel(Base):
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    model: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    firmware_version: Mapped[str] = mapped_column(
        String(50), nullable=False, default=""
    )
    status: Mapped[str] = mapped_column(
        Enum(DeviceStatus), nullable=False, default=DeviceStatus.OFFLINE.value
    )
    connectivity_state: Mapped[str] = mapped_column(
        Enum(ConnectivityState),
        nullable=False,
        default=ConnectivityState.DISCONNECTED.value,
    )
    calibration_status: Mapped[str] = mapped_column(
        Enum(CalibrationStatus),
        nullable=False,
        default=CalibrationStatus.UNCALIBRATED.value,
    )
    supported_plate_formats_json: Mapped[str] = mapped_column(
        Text, nullable=False, default="[]"
    )
    min_volume_ul: Mapped[float] = mapped_column(Float, nullable=False, default=0.1)
    max_volume_ul: Mapped[float] = mapped_column(Float, nullable=False, default=1000.0)
    last_heartbeat: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    @property
    def supported_plate_formats(self) -> list[str]:
        return json.loads(self.supported_plate_formats_json)

    @supported_plate_formats.setter
    def supported_plate_formats(self, value: list[str]) -> None:
        self.supported_plate_formats_json = json.dumps(value)


class ProtocolModel(Base):
    __tablename__ = "protocols"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    supported_plate_formats_json: Mapped[str] = mapped_column(
        Text, nullable=False, default="[]"
    )
    liquid_classes_json: Mapped[str] = mapped_column(
        Text, nullable=False, default="[]"
    )
    validation_rules_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    step_definitions_json: Mapped[str] = mapped_column(
        Text, nullable=False, default="[]"
    )
    approval_state: Mapped[str] = mapped_column(
        Enum(ApprovalState), nullable=False, default=ApprovalState.DRAFT.value
    )


class RunModel(Base):
    __tablename__ = "runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    protocol_id: Mapped[int] = mapped_column(Integer, nullable=False)
    operator: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    assigned_device_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    plate_assignments_json: Mapped[str] = mapped_column(
        Text, nullable=False, default="[]"
    )
    position_mapping_json: Mapped[str] = mapped_column(
        Text, nullable=False, default="{}"
    )
    transfer_plan_json: Mapped[str] = mapped_column(
        Text, nullable=False, default="[]"
    )
    status: Mapped[str] = mapped_column(
        Enum(RunStatus), nullable=False, default=RunStatus.IDLE.value
    )
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    execution_log_json: Mapped[str] = mapped_column(
        Text, nullable=False, default="[]"
    )
    summary_result_json: Mapped[str | None] = mapped_column(Text, nullable=True)


class AuditRecordModel(Base):
    __tablename__ = "audit_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    actor: Mapped[str] = mapped_column(String(200), nullable=False, default="system")
    action_type: Mapped[str] = mapped_column(String(50), nullable=False)
    target_entity: Mapped[str] = mapped_column(String(100), nullable=False)
    target_id: Mapped[str] = mapped_column(String(50), nullable=False)
    timestamp: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    before_state_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    after_state_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
