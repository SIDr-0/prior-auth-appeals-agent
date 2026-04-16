from enum import Enum as PyEnum

from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.control_types import (
    ActorType,
    ArtifactFamily,
    ArtifactLifecycleStatus,
    AuditEventType,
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
    parent_case_id: Mapped[str | None] = mapped_column(
        ForeignKey("case_headers.case_id"),
        nullable=True,
    )
    case_type: Mapped[str] = mapped_column(String(64), nullable=False)
    workflow_family: Mapped[WorkflowFamily] = mapped_column(
        control_vocab_enum(WorkflowFamily),
        nullable=False,
    )
    case_state: Mapped[CaseWorkflowState] = mapped_column(
        control_vocab_enum(CaseWorkflowState),
        nullable=False,
    )
    stop_state: Mapped[StopStateCategory | None] = mapped_column(
        control_vocab_enum(StopStateCategory),
        nullable=True,
    )
    review_status: Mapped[ReviewStatus] = mapped_column(
        control_vocab_enum(ReviewStatus),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
    )

    @property
    def case_workflow_state(self) -> CaseWorkflowState:
        """Backward-compatible alias for existing read paths."""

        return self.case_state

    @property
    def stop_state_category(self) -> StopStateCategory | None:
        """Backward-compatible alias for existing read paths."""

        return self.stop_state


class ArtifactHeaderRecord(Base):
    """Persisted artifact header, separated from versioned control status."""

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
    created_at: Mapped[datetime] = mapped_column(
        DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
    )


class ArtifactVersionRecord(Base):
    """Versioned artifact control record for lifecycle, review, authorship, and supersession."""

    __tablename__ = "artifact_versions"
    __table_args__ = (
        UniqueConstraint("artifact_id", "version_number", name="uq_artifact_versions_artifact_version"),
        CheckConstraint("version_number >= 1", name="ck_artifact_versions_version_number_positive"),
        CheckConstraint(
            "supersedes_version_id IS NULL OR supersedes_version_id != artifact_version_id",
            name="ck_artifact_versions_no_self_supersede",
        ),
    )

    artifact_version_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    artifact_id: Mapped[str] = mapped_column(
        ForeignKey("artifact_headers.artifact_id"),
        nullable=False,
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    lifecycle_status: Mapped[ArtifactLifecycleStatus] = mapped_column(
        control_vocab_enum(ArtifactLifecycleStatus),
        nullable=False,
    )
    review_status: Mapped[ReviewStatus] = mapped_column(
        control_vocab_enum(ReviewStatus),
        nullable=False,
    )
    created_by: Mapped[ActorType] = mapped_column(
        control_vocab_enum(ActorType),
        nullable=False,
    )
    supersedes_version_id: Mapped[str | None] = mapped_column(
        ForeignKey("artifact_versions.artifact_version_id"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
    )


class AuditEventRecord(Base):
    """Append-only audit event for explicit backend actions tied to a case."""

    __tablename__ = "audit_events"

    audit_event_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    case_id: Mapped[str] = mapped_column(
        ForeignKey("case_headers.case_id"),
        nullable=False,
    )
    artifact_id: Mapped[str | None] = mapped_column(
        ForeignKey("artifact_headers.artifact_id"),
        nullable=True,
    )
    artifact_version_id: Mapped[str | None] = mapped_column(
        ForeignKey("artifact_versions.artifact_version_id"),
        nullable=True,
    )
    event_type: Mapped[AuditEventType] = mapped_column(
        control_vocab_enum(AuditEventType),
        nullable=False,
    )
    actor_type: Mapped[ActorType] = mapped_column(
        control_vocab_enum(ActorType),
        nullable=False,
    )
    payload: Mapped[dict[str, object] | None] = mapped_column(JSON(), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(),
        nullable=False,
        server_default=func.current_timestamp(),
    )

    @property
    def event_summary(self) -> str | None:
        """Convenience summary for current read-only surfaces."""

        if not self.payload:
            return None
        summary = self.payload.get("summary")
        return summary if isinstance(summary, str) else None


class LumbarSpineMriIntakeRecord(Base):
    """Structured Phase 1 intake payload stored separately from control headers."""

    __tablename__ = "lumbar_spine_mri_intake_payloads"

    case_id: Mapped[str] = mapped_column(
        ForeignKey("case_headers.case_id"),
        primary_key=True,
    )
    ordered_study_label: Mapped[str] = mapped_column(String(128), nullable=False)
    indication_summary: Mapped[str] = mapped_column(String(255), nullable=False)
    symptom_duration_summary: Mapped[str] = mapped_column(String(255), nullable=False)
    prior_conservative_therapy_summary: Mapped[str] = mapped_column(String(255), nullable=False)
    neurologic_deficit_present: Mapped[bool] = mapped_column(Boolean, nullable=False)
    red_flag_indicator_summary: Mapped[str] = mapped_column(String(255), nullable=False)
    ordering_provider_specialty: Mapped[str] = mapped_column(String(128), nullable=False)
