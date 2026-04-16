from dataclasses import dataclass
from datetime import datetime

from app.domain.control_types import (
    ActorType,
    ArtifactFamily,
    ArtifactLifecycleStatus,
    AuditEventType,
    CaseWorkflowState,
    ReviewStatus,
    WorkflowFamily,
)
from app.persistence.models import (
    PHASE_1_CASE_TYPE,
    ArtifactHeaderRecord,
    ArtifactVersionRecord,
    AuditEventRecord,
    CaseHeaderRecord,
    LumbarSpineMriIntakeRecord,
)


@dataclass(frozen=True)
class SyntheticSeed:
    """Minimal synthetic dataset spanning both workflow families and lineage controls."""

    case_headers: list[CaseHeaderRecord]
    artifact_headers: list[ArtifactHeaderRecord]
    artifact_versions: list[ArtifactVersionRecord]
    intake_payloads: list[LumbarSpineMriIntakeRecord]
    audit_events: list[AuditEventRecord]


def build_synthetic_header_seed() -> SyntheticSeed:
    """Return a synthetic Phase 1 dataset with explicit appeal lineage and audit history."""

    parent_case_id = "case-prior-auth-001"
    child_case_id = "case-appeal-001"

    extracted_evidence_id = "artifact-extracted-evidence-001"
    fact_package_id = "artifact-fact-package-001"
    denial_classification_id = "artifact-denial-classification-001"
    appeal_draft_id = "artifact-appeal-draft-001"

    extracted_evidence_version_id = "artifact-version-extracted-evidence-001"
    fact_package_version_id = "artifact-version-fact-package-001"
    denial_classification_version_id = "artifact-version-denial-classification-001"
    appeal_draft_version_id = "artifact-version-appeal-draft-001"

    return SyntheticSeed(
        case_headers=[
            CaseHeaderRecord(
                case_id=parent_case_id,
                parent_case_id=None,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_state=CaseWorkflowState.PRIOR_AUTH_READY_FOR_REVIEW,
                stop_state=None,
                review_status=ReviewStatus.UNDER_REVIEW,
                created_at=datetime(2026, 4, 15, 9, 0, 0),
            ),
            CaseHeaderRecord(
                case_id=child_case_id,
                parent_case_id=parent_case_id,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.FIRST_LEVEL_APPEAL_PREPARATION,
                case_state=CaseWorkflowState.APPEAL_PREP_IN_PROGRESS,
                stop_state=None,
                review_status=ReviewStatus.NOT_REVIEWED,
                created_at=datetime(2026, 4, 15, 9, 10, 0),
            ),
        ],
        artifact_headers=[
            ArtifactHeaderRecord(
                artifact_id=extracted_evidence_id,
                case_id=parent_case_id,
                artifact_family=ArtifactFamily.EXTRACTED_EVIDENCE,
                created_at=datetime(2026, 4, 15, 9, 1, 0),
                updated_at=datetime(2026, 4, 15, 9, 1, 0),
            ),
            ArtifactHeaderRecord(
                artifact_id=fact_package_id,
                case_id=parent_case_id,
                artifact_family=ArtifactFamily.FACT_PACKAGE,
                created_at=datetime(2026, 4, 15, 9, 4, 0),
                updated_at=datetime(2026, 4, 15, 9, 4, 0),
            ),
            ArtifactHeaderRecord(
                artifact_id=denial_classification_id,
                case_id=child_case_id,
                artifact_family=ArtifactFamily.DENIAL_CLASSIFICATION,
                created_at=datetime(2026, 4, 15, 9, 11, 0),
                updated_at=datetime(2026, 4, 15, 9, 11, 0),
            ),
            ArtifactHeaderRecord(
                artifact_id=appeal_draft_id,
                case_id=child_case_id,
                artifact_family=ArtifactFamily.APPEAL_DRAFT,
                created_at=datetime(2026, 4, 15, 9, 14, 0),
                updated_at=datetime(2026, 4, 15, 9, 14, 0),
            ),
        ],
        artifact_versions=[
            ArtifactVersionRecord(
                artifact_version_id=extracted_evidence_version_id,
                artifact_id=extracted_evidence_id,
                version_number=1,
                lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
                review_status=ReviewStatus.APPROVED,
                created_by=ActorType.SEED_LOADER,
                supersedes_version_id=None,
                created_at=datetime(2026, 4, 15, 9, 1, 0),
                updated_at=datetime(2026, 4, 15, 9, 1, 0),
            ),
            ArtifactVersionRecord(
                artifact_version_id=fact_package_version_id,
                artifact_id=fact_package_id,
                version_number=1,
                lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
                review_status=ReviewStatus.APPROVED,
                created_by=ActorType.REVIEWER,
                supersedes_version_id=None,
                created_at=datetime(2026, 4, 15, 9, 4, 0),
                updated_at=datetime(2026, 4, 15, 9, 4, 0),
            ),
            ArtifactVersionRecord(
                artifact_version_id=denial_classification_version_id,
                artifact_id=denial_classification_id,
                version_number=1,
                lifecycle_status=ArtifactLifecycleStatus.SCHEMA_VALID,
                review_status=ReviewStatus.UNDER_REVIEW,
                created_by=ActorType.SEED_LOADER,
                supersedes_version_id=None,
                created_at=datetime(2026, 4, 15, 9, 11, 0),
                updated_at=datetime(2026, 4, 15, 9, 11, 0),
            ),
            ArtifactVersionRecord(
                artifact_version_id=appeal_draft_version_id,
                artifact_id=appeal_draft_id,
                version_number=1,
                lifecycle_status=ArtifactLifecycleStatus.PROPOSED,
                review_status=ReviewStatus.NOT_REVIEWED,
                created_by=ActorType.REVIEWER,
                supersedes_version_id=None,
                created_at=datetime(2026, 4, 15, 9, 14, 0),
                updated_at=datetime(2026, 4, 15, 9, 14, 0),
            ),
        ],
        intake_payloads=[
            LumbarSpineMriIntakeRecord(
                case_id=parent_case_id,
                ordered_study_label="MRI lumbar spine without contrast",
                indication_summary="Persistent low back pain with left-leg radicular symptoms.",
                symptom_duration_summary="Symptoms present for 8 weeks despite activity modification.",
                prior_conservative_therapy_summary="Completed supervised physical therapy and NSAID trial without sufficient relief.",
                neurologic_deficit_present=False,
                red_flag_indicator_summary="No bowel, bladder, constitutional, or infectious red-flag features reported.",
                ordering_provider_specialty="physical_medicine_and_rehabilitation",
            )
        ],
        audit_events=[
            AuditEventRecord(
                audit_event_id="audit-case-created-001",
                case_id=parent_case_id,
                artifact_id=None,
                artifact_version_id=None,
                event_type=AuditEventType.CASE_CREATED,
                actor_type=ActorType.SEED_LOADER,
                payload={"summary": "Synthetic prior-auth case created.", "workflow_family": "prior_auth_preparation"},
                created_at=datetime(2026, 4, 15, 9, 0, 0),
            ),
            AuditEventRecord(
                audit_event_id="audit-artifact-version-created-001",
                case_id=parent_case_id,
                artifact_id=fact_package_id,
                artifact_version_id=fact_package_version_id,
                event_type=AuditEventType.ARTIFACT_VERSION_CREATED,
                actor_type=ActorType.REVIEWER,
                payload={"summary": "Synthetic fact package version linked to the prior-auth case.", "version_number": 1},
                created_at=datetime(2026, 4, 15, 9, 5, 0),
            ),
            AuditEventRecord(
                audit_event_id="audit-appeal-created-001",
                case_id=child_case_id,
                artifact_id=None,
                artifact_version_id=None,
                event_type=AuditEventType.CASE_LINKED_TO_PARENT,
                actor_type=ActorType.SEED_LOADER,
                payload={"summary": "Synthetic appeal case created with parent linkage.", "parent_case_id": parent_case_id},
                created_at=datetime(2026, 4, 15, 9, 10, 0),
            ),
            AuditEventRecord(
                audit_event_id="audit-appeal-draft-version-created-001",
                case_id=child_case_id,
                artifact_id=appeal_draft_id,
                artifact_version_id=appeal_draft_version_id,
                event_type=AuditEventType.ARTIFACT_VERSION_CREATED,
                actor_type=ActorType.REVIEWER,
                payload={"summary": "Synthetic appeal draft version linked to the appeal case.", "version_number": 1},
                created_at=datetime(2026, 4, 15, 9, 15, 0),
            ),
        ],
    )
