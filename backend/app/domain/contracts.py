from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.domain.control_types import (
    ActorType,
    ArtifactFamily,
    ArtifactLifecycleStatus,
    AuditEventType,
    CaseWorkflowState,
    CriterionStatus,
    EvidenceType,
    PriorAuthEvaluationOutcome,
    ReviewStatus,
    SourceDocumentType,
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


class SourceDocumentSummary(BaseModel):
    """Bounded read model for passive source documents."""

    model_config = ConfigDict(extra="forbid")

    source_document_id: str
    case_id: str
    document_type: SourceDocumentType
    title: str
    document_date: str | None = None
    content_summary: str


class PolicyCriterionSummary(BaseModel):
    """Ordered policy criterion definition for one case-bound policy snapshot."""

    model_config = ConfigDict(extra="forbid")

    policy_criterion_id: str
    criterion_order: int
    criterion_key: str
    description: str


class PolicySnapshotSummary(BaseModel):
    """Bounded policy snapshot summary used by one case."""

    model_config = ConfigDict(extra="forbid")

    policy_snapshot_id: str
    case_id: str
    policy_identifier: str
    title: str
    policy_version: str | None = None
    effective_date: str | None = None
    criteria: list[PolicyCriterionSummary]


class EvidenceLedgerEntrySummary(BaseModel):
    """Bounded evidence ledger entry with explicit source provenance."""

    model_config = ConfigDict(extra="forbid")

    evidence_ledger_entry_id: str
    case_id: str
    source_document_id: str
    evidence_type: EvidenceType
    fact_text: str
    provenance_locator: str
    is_verified: bool


class CaseCriterionAssessmentSummary(BaseModel):
    """Structured criterion-level internal evaluation with linked evidence ids."""

    model_config = ConfigDict(extra="forbid")

    case_criterion_assessment_id: str
    case_id: str
    policy_criterion_id: str
    criterion_status: CriterionStatus
    rationale_summary: str
    requires_escalation: bool
    evidence_ledger_entry_ids: list[str]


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


class PriorAuthReadinessCriterionSummary(BaseModel):
    """Deterministic criterion-level line item for readiness summary artifacts."""

    model_config = ConfigDict(extra="forbid")

    policy_criterion_id: str
    criterion_key: str
    criterion_status: CriterionStatus
    rationale_summary: str
    evidence_count: int


class PriorAuthReadinessSummary(BaseModel):
    """Canonical structured readiness artifact payload for the prior-auth branch."""

    model_config = ConfigDict(extra="forbid")

    artifact_version_id: str
    case_id: str
    policy_snapshot_id: str
    outcome: PriorAuthEvaluationOutcome
    applicable_criteria_count: int
    satisfied_criteria_count: int
    not_applicable_criteria_count: int
    criteria: list[PriorAuthReadinessCriterionSummary]


class PriorAuthMissingEvidenceCriterionSummary(BaseModel):
    """Deterministic missing-evidence line item for blocked prior-auth artifacts."""

    model_config = ConfigDict(extra="forbid")

    policy_criterion_id: str
    criterion_key: str
    criterion_status: CriterionStatus
    rationale_summary: str
    requires_escalation: bool
    evidence_count: int


class PriorAuthMissingEvidenceSummary(BaseModel):
    """Canonical structured missing-evidence artifact payload for the prior-auth branch."""

    model_config = ConfigDict(extra="forbid")

    artifact_version_id: str
    case_id: str
    policy_snapshot_id: str
    outcome: PriorAuthEvaluationOutcome
    blocking_criteria_count: int
    applicable_criteria_count: int
    criteria: list[PriorAuthMissingEvidenceCriterionSummary]
