"""Validation error type — ADR-009 (Error suffix convention)."""

from dataclasses import dataclass, field


@dataclass
class ValidationError:
    """A single validation issue found in a transfer plan."""

    code: str
    message: str
    well_reference: str | None = None
    step_number: int | None = None


@dataclass
class ValidationResult:
    """Aggregated result of validating a transfer plan."""

    is_valid: bool
    errors: list[ValidationError] = field(default_factory=list)

    def add_error(
        self,
        code: str,
        message: str,
        well_reference: str | None = None,
        step_number: int | None = None,
    ) -> None:
        self.errors.append(
            ValidationError(
                code=code,
                message=message,
                well_reference=well_reference,
                step_number=step_number,
            )
        )
        self.is_valid = False
