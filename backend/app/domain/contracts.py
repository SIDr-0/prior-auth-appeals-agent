from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.domain.control_types import (
    ArtifactFamily,
    ArtifactLifecycleStatus,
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
    case_workflow_state: CaseWorkflowState
    stop_state_category: StopStateCategory | None = None


class ArtifactHeader(BaseModel):
    """Artifact-level control header without case workflow progression semantics."""

    model_config = ConfigDict(extra="forbid")

    artifact_id: str
    case_id: str
    artifact_family: ArtifactFamily
    lifecycle_status: ArtifactLifecycleStatus
    review_status: ReviewStatus
    version_number: int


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
