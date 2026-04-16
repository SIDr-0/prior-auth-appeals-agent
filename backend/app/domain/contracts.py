from typing import Literal

from pydantic import BaseModel, ConfigDict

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


CaseType = Literal["adult_outpatient_lumbar_spine_mri"]


class CaseHeader(BaseModel):
    """Case-level control header without artifact lifecycle or review semantics."""

    model_config = ConfigDict(extra="forbid")

    case_id: str
    parent_case_id: str | None = None
    case_type: CaseType
    workflow_family: WorkflowFamily
    case_state: CaseWorkflowState
    stop_state: StopStateCategory | None = None
    review_status: ReviewStatus


class ArtifactHeader(BaseModel):
    """Artifact-level control header without case workflow progression semantics."""

    model_config = ConfigDict(extra="forbid")

    artifact_id: str
    artifact_version_id: str
    case_id: str
    artifact_family: ArtifactFamily
    lifecycle_status: ArtifactLifecycleStatus
    review_status: ReviewStatus
    created_by: ActorType
    version_number: int


class AuditEvent(BaseModel):
    """Internal audit event contract for case, artifact, and version traceability."""

    model_config = ConfigDict(extra="forbid")

    audit_event_id: str
    case_id: str
    artifact_id: str | None = None
    artifact_version_id: str | None = None
    event_type: AuditEventType
    actor_type: ActorType
    payload: dict[str, object] | None = None


class LumbarSpineMriIntakePayload(BaseModel):
    """Structured synthetic intake payload for Phase 1 lumbar spine MRI cases."""

    model_config = ConfigDict(extra="forbid")

    ordered_study_label: str
    indication_summary: str
    symptom_duration_summary: str
    prior_conservative_therapy_summary: str
    neurologic_deficit_present: bool
    red_flag_indicator_summary: str
    ordering_provider_specialty: str
