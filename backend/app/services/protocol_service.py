from sqlalchemy.orm import Session

from app.domain.enums import ApprovalState
from app.domain.protocol import Protocol
from app.persistence.repositories.protocol_repository import ProtocolRepository

# Valid approval state transitions
_VALID_TRANSITIONS: dict[ApprovalState, set[ApprovalState]] = {
    ApprovalState.DRAFT: {ApprovalState.PENDING_REVIEW, ApprovalState.ARCHIVED},
    ApprovalState.PENDING_REVIEW: {
        ApprovalState.APPROVED,
        ApprovalState.REJECTED,
    },
    ApprovalState.APPROVED: {ApprovalState.ARCHIVED},
    ApprovalState.REJECTED: {ApprovalState.DRAFT},
    ApprovalState.ARCHIVED: set(),
}


class ProtocolService:
    """Business logic for protocol management — version control and approval workflow."""

    def __init__(self, db: Session) -> None:
        self._repo = ProtocolRepository(db)

    def get_all(self) -> list[Protocol]:
        return self._repo.get_all()

    def get_by_id(self, protocol_id: int) -> Protocol | None:
        return self._repo.get_by_id(protocol_id)

    def create(self, protocol: Protocol) -> Protocol:
        protocol.version = 1
        protocol.approval_state = ApprovalState.DRAFT
        return self._repo.create(protocol)

    def update(self, protocol_id: int, protocol: Protocol) -> Protocol | None:
        existing = self._repo.get_by_id(protocol_id)
        if not existing:
            return None

        # Auto-increment version on content change
        if self._has_content_changed(existing, protocol):
            protocol.version = existing.version + 1

        # Reset approval state to Draft when content changes and was approved
        if (
            self._has_content_changed(existing, protocol)
            and existing.approval_state == ApprovalState.APPROVED
        ):
            protocol.approval_state = ApprovalState.DRAFT

        return self._repo.update(protocol_id, protocol)

    def delete(self, protocol_id: int) -> bool:
        return self._repo.delete(protocol_id)

    def transition_approval(
        self, protocol_id: int, new_state: ApprovalState
    ) -> Protocol | None:
        """Transition the approval state, enforcing valid state transitions."""
        existing = self._repo.get_by_id(protocol_id)
        if not existing:
            return None

        valid_targets = _VALID_TRANSITIONS.get(existing.approval_state, set())
        if new_state not in valid_targets:
            msg = (
                f"Cannot transition from {existing.approval_state.value} "
                f"to {new_state.value}. "
                f"Valid targets: {[s.value for s in valid_targets]}"
            )
            raise ValueError(msg)

        existing.approval_state = new_state
        return self._repo.update(protocol_id, existing)

    @staticmethod
    def _has_content_changed(existing: Protocol, updated: Protocol) -> bool:
        return (
            existing.name != updated.name
            or existing.description != updated.description
            or existing.step_definitions != updated.step_definitions
            or existing.supported_plate_formats != updated.supported_plate_formats
            or existing.liquid_classes != updated.liquid_classes
            or existing.validation_rules != updated.validation_rules
        )
