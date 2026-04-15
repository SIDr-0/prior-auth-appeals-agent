from enum import Enum as PyEnum

from sqlalchemy import CheckConstraint, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.control_types import (
    ArtifactFamily,
    ArtifactLifecycleStatus,
    CaseWorkflowState,
    ReviewStatus,
    StopStateCategory,
    WorkflowFamily,
)
from app.persistence.base import Base


PHASE_1_CASE_TYPE = "adult_outpatient_lumbar_spine_mri"


def control_vocab_enum(enum_type: type[PyEnum]) -> Enum:
    """Store explicit enum values while preserving typed Python enum behavior."""

    return Enum(
        enum_type,
        create_constraint=True,
        native_enum=False,
        validate_strings=True,
        values_callable=lambda enum_cls: [member.value for member in enum_cls],
    )


class CaseHeaderRecord(Base):
    """Persisted case control header without artifact-level control fields."""

    __tablename__ = "case_headers"
    __table_args__ = (
        CheckConstraint(
            f"case_type = '{PHASE_1_CASE_TYPE}'",
            name="ck_case_headers_case_type_phase_1",
        ),
    )

    case_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    case_type: Mapped[str] = mapped_column(String(64), nullable=False)
    workflow_family: Mapped[WorkflowFamily] = mapped_column(
        control_vocab_enum(WorkflowFamily),
        nullable=False,
    )
    case_workflow_state: Mapped[CaseWorkflowState] = mapped_column(
        control_vocab_enum(CaseWorkflowState),
        nullable=False,
    )
    stop_state_category: Mapped[StopStateCategory | None] = mapped_column(
        control_vocab_enum(StopStateCategory),
        nullable=True,
    )


class ArtifactHeaderRecord(Base):
    """Persisted artifact control header without case workflow progression fields."""

    __tablename__ = "artifact_headers"

    artifact_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    case_id: Mapped[str] = mapped_column(
        ForeignKey("case_headers.case_id"),
        nullable=False,
    )
    artifact_family: Mapped[ArtifactFamily] = mapped_column(
        control_vocab_enum(ArtifactFamily),
        nullable=False,
    )
    lifecycle_status: Mapped[ArtifactLifecycleStatus] = mapped_column(
        control_vocab_enum(ArtifactLifecycleStatus),
        nullable=False,
    )
    review_status: Mapped[ReviewStatus] = mapped_column(
        control_vocab_enum(ReviewStatus),
        nullable=False,
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
