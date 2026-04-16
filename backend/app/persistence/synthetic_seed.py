from dataclasses import dataclass
from datetime import datetime

from app.domain.control_types import (
    ArtifactFamily,
    ArtifactLifecycleStatus,
    CaseWorkflowState,
    ReviewStatus,
    WorkflowFamily,
)
from app.persistence.models import (
    PHASE_1_CASE_TYPE,
    ArtifactHeaderRecord,
    AuditEventRecord,
    CaseHeaderRecord,
)


@dataclass(frozen=True)
class SyntheticHeaderSeed:
    """Minimal synthetic header-level records for local persistence tests."""

    case_headers: list[CaseHeaderRecord]
    artifact_headers: list[ArtifactHeaderRecord]
    audit_events: list[AuditEventRecord]


def build_synthetic_header_seed() -> SyntheticHeaderSeed:
    """Return a tiny synthetic dataset spanning case, artifact, and audit headers."""

    parent_case_id = "case-prior-auth-001"
    child_case_id = "case-appeal-001"

    return SyntheticHeaderSeed(
        case_headers=[
            CaseHeaderRecord(
                case_id=parent_case_id,
                parent_case_id=None,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_workflow_state=CaseWorkflowState.PRIOR_AUTH_READY_FOR_REVIEW,
                stop_state_category=None,
            ),
            CaseHeaderRecord(
                case_id=child_case_id,
                parent_case_id=parent_case_id,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.FIRST_LEVEL_APPEAL_PREPARATION,
                case_workflow_state=CaseWorkflowState.APPEAL_PREP_IN_PROGRESS,
                stop_state_category=None,
            ),
        ],
        artifact_headers=[
            ArtifactHeaderRecord(
                artifact_id="artifact-extracted-evidence-001",
                case_id=parent_case_id,
                artifact_family=ArtifactFamily.EXTRACTED_EVIDENCE,
                lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
                review_status=ReviewStatus.APPROVED,
                version_number=1,
            ),
            ArtifactHeaderRecord(
                artifact_id="artifact-fact-package-001",
                case_id=parent_case_id,
                artifact_family=ArtifactFamily.FACT_PACKAGE,
                lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
                review_status=ReviewStatus.APPROVED,
                version_number=1,
            ),
            ArtifactHeaderRecord(
                artifact_id="artifact-denial-classification-001",
                case_id=child_case_id,
                artifact_family=ArtifactFamily.DENIAL_CLASSIFICATION,
                lifecycle_status=ArtifactLifecycleStatus.SCHEMA_VALID,
                review_status=ReviewStatus.UNDER_REVIEW,
                version_number=1,
            ),
            ArtifactHeaderRecord(
                artifact_id="artifact-appeal-draft-001",
                case_id=child_case_id,
                artifact_family=ArtifactFamily.APPEAL_DRAFT,
                lifecycle_status=ArtifactLifecycleStatus.PROPOSED,
                review_status=ReviewStatus.NOT_REVIEWED,
                version_number=1,
            ),
        ],
        audit_events=[
            AuditEventRecord(
                audit_event_id="audit-case-created-001",
                case_id=parent_case_id,
                artifact_id=None,
                event_type="case_header_created",
                actor_type="system",
                event_summary="Synthetic prior-auth case header created.",
                created_at=datetime(2026, 4, 15, 9, 0, 0),
            ),
            AuditEventRecord(
                audit_event_id="audit-artifact-linked-001",
                case_id=parent_case_id,
                artifact_id="artifact-fact-package-001",
                event_type="artifact_header_linked",
                actor_type="reviewer",
                event_summary="Synthetic fact package header linked to prior-auth case.",
                created_at=datetime(2026, 4, 15, 9, 5, 0),
            ),
            AuditEventRecord(
                audit_event_id="audit-appeal-created-001",
                case_id=child_case_id,
                artifact_id=None,
                event_type="appeal_case_header_created",
                actor_type="system",
                event_summary="Synthetic appeal case header created with parent linkage.",
                created_at=datetime(2026, 4, 15, 9, 10, 0),
            ),
            AuditEventRecord(
                audit_event_id="audit-appeal-draft-linked-001",
                case_id=child_case_id,
                artifact_id="artifact-appeal-draft-001",
                event_type="artifact_header_linked",
                actor_type="reviewer",
                event_summary="Synthetic appeal draft header linked to appeal case.",
                created_at=datetime(2026, 4, 15, 9, 15, 0),
            ),
        ],
    )
