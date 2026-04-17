from dataclasses import dataclass
from datetime import date, datetime

from app.domain.control_types import (
    ActorType,
    ArtifactFamily,
    ArtifactLifecycleStatus,
    AuditEventType,
    CaseWorkflowState,
    CriterionStatus,
    EvidenceType,
    ReviewStatus,
    SourceDocumentType,
    StopStateCategory,
    WorkflowFamily,
)
from app.persistence.models import (
    PHASE_1_CASE_TYPE,
    ArtifactHeaderRecord,
    ArtifactVersionRecord,
    AuditEventRecord,
    CaseCriterionAssessmentRecord,
    CaseHeaderRecord,
    CriterionAssessmentEvidenceLinkRecord,
    EvidenceLedgerEntryRecord,
    LumbarSpineMriIntakeRecord,
    PolicyCriterionRecord,
    PolicySnapshotRecord,
    SourceDocumentRecord,
)


@dataclass(frozen=True)
class SyntheticSeed:
    """Minimal synthetic dataset spanning both workflow families and truth-layer controls."""

    case_headers: list[CaseHeaderRecord]
    artifact_headers: list[ArtifactHeaderRecord]
    artifact_versions: list[ArtifactVersionRecord]
    intake_payloads: list[LumbarSpineMriIntakeRecord]
    source_documents: list[SourceDocumentRecord]
    policy_snapshots: list[PolicySnapshotRecord]
    policy_criteria: list[PolicyCriterionRecord]
    evidence_ledger_entries: list[EvidenceLedgerEntryRecord]
    case_criterion_assessments: list[CaseCriterionAssessmentRecord]
    criterion_assessment_evidence_links: list[CriterionAssessmentEvidenceLinkRecord]
    audit_events: list[AuditEventRecord]


def build_synthetic_header_seed() -> SyntheticSeed:
    """Return a synthetic Phase 1 dataset with blocked, ready, escalated, and appeal cases."""

    parent_case_id = "case-prior-auth-001"
    ready_case_id = "case-prior-auth-ready-001"
    escalated_case_id = "case-prior-auth-escalated-001"
    child_case_id = "case-appeal-001"

    extracted_evidence_id = "artifact-extracted-evidence-001"
    fact_package_id = "artifact-fact-package-001"
    ready_extracted_evidence_id = "artifact-extracted-evidence-ready-001"
    ready_fact_package_id = "artifact-fact-package-ready-001"
    escalated_extracted_evidence_id = "artifact-extracted-evidence-escalated-001"
    denial_classification_id = "artifact-denial-classification-001"
    appeal_draft_id = "artifact-appeal-draft-001"

    extracted_evidence_version_id = "artifact-version-extracted-evidence-001"
    fact_package_version_id = "artifact-version-fact-package-001"
    ready_extracted_evidence_version_id = "artifact-version-extracted-evidence-ready-001"
    ready_fact_package_version_id = "artifact-version-fact-package-ready-001"
    escalated_extracted_evidence_version_id = "artifact-version-extracted-evidence-escalated-001"
    denial_classification_version_id = "artifact-version-denial-classification-001"
    appeal_draft_version_id = "artifact-version-appeal-draft-001"
    prior_policy_snapshot_id = "policy-snapshot-prior-auth-001"
    ready_policy_snapshot_id = "policy-snapshot-prior-auth-ready-001"
    escalated_policy_snapshot_id = "policy-snapshot-prior-auth-escalated-001"
    appeal_policy_snapshot_id = "policy-snapshot-appeal-001"
    prior_criterion_duration_id = "policy-criterion-prior-auth-duration"
    prior_criterion_therapy_id = "policy-criterion-prior-auth-therapy"
    prior_criterion_deficit_id = "policy-criterion-prior-auth-deficit"
    ready_criterion_duration_id = "policy-criterion-prior-auth-ready-duration"
    ready_criterion_therapy_id = "policy-criterion-prior-auth-ready-therapy"
    ready_criterion_deficit_id = "policy-criterion-prior-auth-ready-deficit"
    escalated_criterion_duration_id = "policy-criterion-prior-auth-escalated-duration"
    escalated_criterion_therapy_id = "policy-criterion-prior-auth-escalated-therapy"
    escalated_criterion_deficit_id = "policy-criterion-prior-auth-escalated-deficit"
    appeal_criterion_denial_id = "policy-criterion-appeal-denial"
    appeal_criterion_clinical_id = "policy-criterion-appeal-clinical"
    appeal_criterion_gap_id = "policy-criterion-appeal-gap"
    prior_order_doc_id = "source-document-prior-order-001"
    prior_therapy_doc_id = "source-document-prior-therapy-001"
    ready_order_doc_id = "source-document-prior-ready-order-001"
    ready_therapy_doc_id = "source-document-prior-ready-therapy-001"
    escalated_order_doc_id = "source-document-prior-escalated-order-001"
    escalated_therapy_doc_id = "source-document-prior-escalated-therapy-001"
    appeal_denial_doc_id = "source-document-appeal-denial-001"
    appeal_follow_up_doc_id = "source-document-appeal-follow-up-001"
    prior_evidence_duration_id = "evidence-prior-duration-001"
    prior_evidence_therapy_id = "evidence-prior-therapy-001"
    ready_evidence_duration_id = "evidence-prior-ready-duration-001"
    ready_evidence_therapy_id = "evidence-prior-ready-therapy-001"
    ready_evidence_deficit_id = "evidence-prior-ready-deficit-001"
    escalated_evidence_duration_id = "evidence-prior-escalated-duration-001"
    escalated_evidence_therapy_id = "evidence-prior-escalated-therapy-001"
    escalated_evidence_deficit_id = "evidence-prior-escalated-deficit-001"
    appeal_evidence_denial_id = "evidence-appeal-denial-001"
    appeal_evidence_clinical_id = "evidence-appeal-clinical-001"

    return SyntheticSeed(
        case_headers=[
            CaseHeaderRecord(
                case_id=parent_case_id,
                parent_case_id=None,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_state=CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS,
                stop_state=StopStateCategory.BLOCKED_NON_TERMINAL,
                review_status=ReviewStatus.NOT_REVIEWED,
                created_at=datetime(2026, 4, 15, 9, 0, 0),
            ),
            CaseHeaderRecord(
                case_id=ready_case_id,
                parent_case_id=None,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_state=CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS,
                stop_state=None,
                review_status=ReviewStatus.NOT_REVIEWED,
                created_at=datetime(2026, 4, 15, 8, 30, 0),
            ),
            CaseHeaderRecord(
                case_id=escalated_case_id,
                parent_case_id=None,
                case_type=PHASE_1_CASE_TYPE,
                workflow_family=WorkflowFamily.PRIOR_AUTH_PREPARATION,
                case_state=CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS,
                stop_state=StopStateCategory.ESCALATION_REQUIRED,
                review_status=ReviewStatus.NOT_REVIEWED,
                created_at=datetime(2026, 4, 15, 8, 45, 0),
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
                artifact_id=ready_extracted_evidence_id,
                case_id=ready_case_id,
                artifact_family=ArtifactFamily.EXTRACTED_EVIDENCE,
                created_at=datetime(2026, 4, 15, 8, 31, 0),
                updated_at=datetime(2026, 4, 15, 8, 31, 0),
            ),
            ArtifactHeaderRecord(
                artifact_id=ready_fact_package_id,
                case_id=ready_case_id,
                artifact_family=ArtifactFamily.FACT_PACKAGE,
                created_at=datetime(2026, 4, 15, 8, 34, 0),
                updated_at=datetime(2026, 4, 15, 8, 34, 0),
            ),
            ArtifactHeaderRecord(
                artifact_id=escalated_extracted_evidence_id,
                case_id=escalated_case_id,
                artifact_family=ArtifactFamily.EXTRACTED_EVIDENCE,
                created_at=datetime(2026, 4, 15, 8, 46, 0),
                updated_at=datetime(2026, 4, 15, 8, 46, 0),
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
                artifact_version_id=ready_extracted_evidence_version_id,
                artifact_id=ready_extracted_evidence_id,
                version_number=1,
                lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
                review_status=ReviewStatus.APPROVED,
                created_by=ActorType.SEED_LOADER,
                supersedes_version_id=None,
                created_at=datetime(2026, 4, 15, 8, 31, 0),
                updated_at=datetime(2026, 4, 15, 8, 31, 0),
            ),
            ArtifactVersionRecord(
                artifact_version_id=ready_fact_package_version_id,
                artifact_id=ready_fact_package_id,
                version_number=1,
                lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
                review_status=ReviewStatus.APPROVED,
                created_by=ActorType.REVIEWER,
                supersedes_version_id=None,
                created_at=datetime(2026, 4, 15, 8, 34, 0),
                updated_at=datetime(2026, 4, 15, 8, 34, 0),
            ),
            ArtifactVersionRecord(
                artifact_version_id=escalated_extracted_evidence_version_id,
                artifact_id=escalated_extracted_evidence_id,
                version_number=1,
                lifecycle_status=ArtifactLifecycleStatus.CANONICAL,
                review_status=ReviewStatus.APPROVED,
                created_by=ActorType.SEED_LOADER,
                supersedes_version_id=None,
                created_at=datetime(2026, 4, 15, 8, 46, 0),
                updated_at=datetime(2026, 4, 15, 8, 46, 0),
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
            ),
            LumbarSpineMriIntakeRecord(
                case_id=ready_case_id,
                ordered_study_label="MRI lumbar spine without contrast",
                indication_summary="Persistent low back pain with right-sided radicular symptoms.",
                symptom_duration_summary="Symptoms present for 7 weeks despite medication and exercise.",
                prior_conservative_therapy_summary="Completed supervised physical therapy and home exercise program with limited relief.",
                neurologic_deficit_present=True,
                red_flag_indicator_summary="No cauda equina or infectious red-flag features reported.",
                ordering_provider_specialty="orthopedic_spine",
            ),
            LumbarSpineMriIntakeRecord(
                case_id=escalated_case_id,
                ordered_study_label="MRI lumbar spine without contrast",
                indication_summary="Persistent low back pain with intermittent left-foot weakness complaints.",
                symptom_duration_summary="Symptoms present for 9 weeks despite therapy and NSAIDs.",
                prior_conservative_therapy_summary="Completed conservative therapy but objective findings remain unclear.",
                neurologic_deficit_present=False,
                red_flag_indicator_summary="No bowel or bladder red-flag features reported.",
                ordering_provider_specialty="pain_medicine",
            ),
        ],
        source_documents=[
            SourceDocumentRecord(
                source_document_id=prior_order_doc_id,
                case_id=parent_case_id,
                document_type=SourceDocumentType.ORDER_NOTE,
                title="Synthetic lumbar MRI order note",
                synthetic_identifier="DOC-PA-ORDER-001",
                document_date=date(2026, 4, 10),
                body_text="Ordering clinician documents eight weeks of lumbar pain with left-sided radicular symptoms and failed NSAID treatment.",
                content_payload={"summary": "Order note captures prolonged symptoms and radicular pain for the requested MRI."},
                provenance_metadata={"source_system": "synthetic_ehr", "entered_by": "seed_loader"},
                created_at=datetime(2026, 4, 15, 9, 0, 30),
            ),
            SourceDocumentRecord(
                source_document_id=prior_therapy_doc_id,
                case_id=parent_case_id,
                document_type=SourceDocumentType.THERAPY_NOTE,
                title="Synthetic physical therapy progress note",
                synthetic_identifier="DOC-PA-THERAPY-001",
                document_date=date(2026, 4, 8),
                body_text="Physical therapy note documents supervised therapy sessions with persistent pain and limited improvement; no focal motor deficit documented.",
                content_payload={"summary": "Therapy note supports conservative treatment completion but does not document a focal neurologic deficit."},
                provenance_metadata={"source_system": "synthetic_rehab_module", "entered_by": "seed_loader"},
                created_at=datetime(2026, 4, 15, 9, 1, 0),
            ),
            SourceDocumentRecord(
                source_document_id=ready_order_doc_id,
                case_id=ready_case_id,
                document_type=SourceDocumentType.ORDER_NOTE,
                title="Synthetic ready-case lumbar MRI order note",
                synthetic_identifier="DOC-PA-READY-ORDER-001",
                document_date=date(2026, 4, 9),
                body_text="Ordering clinician documents seven weeks of lumbar pain with right-leg radicular symptoms and mild dorsiflexion weakness.",
                content_payload={"summary": "Order note captures prolonged symptoms, radicular pain, and focal weakness."},
                provenance_metadata={"source_system": "synthetic_ehr", "entered_by": "seed_loader"},
                created_at=datetime(2026, 4, 15, 8, 30, 30),
            ),
            SourceDocumentRecord(
                source_document_id=ready_therapy_doc_id,
                case_id=ready_case_id,
                document_type=SourceDocumentType.THERAPY_NOTE,
                title="Synthetic ready-case therapy note",
                synthetic_identifier="DOC-PA-READY-THERAPY-001",
                document_date=date(2026, 4, 7),
                body_text="Therapy note documents six weeks of supervised therapy and a home exercise program without sufficient improvement.",
                content_payload={"summary": "Therapy note supports completed conservative therapy before imaging."},
                provenance_metadata={"source_system": "synthetic_rehab_module", "entered_by": "seed_loader"},
                created_at=datetime(2026, 4, 15, 8, 31, 0),
            ),
            SourceDocumentRecord(
                source_document_id=escalated_order_doc_id,
                case_id=escalated_case_id,
                document_type=SourceDocumentType.ORDER_NOTE,
                title="Synthetic escalated-case lumbar MRI order note",
                synthetic_identifier="DOC-PA-ESCALATED-ORDER-001",
                document_date=date(2026, 4, 9),
                body_text="Ordering clinician documents nine weeks of pain with intermittent weakness complaints but no consistent motor deficit on exam.",
                content_payload={"summary": "Order note supports duration but leaves neurologic support unresolved."},
                provenance_metadata={"source_system": "synthetic_ehr", "entered_by": "seed_loader"},
                created_at=datetime(2026, 4, 15, 8, 45, 30),
            ),
            SourceDocumentRecord(
                source_document_id=escalated_therapy_doc_id,
                case_id=escalated_case_id,
                document_type=SourceDocumentType.THERAPY_NOTE,
                title="Synthetic escalated-case therapy note",
                synthetic_identifier="DOC-PA-ESCALATED-THERAPY-001",
                document_date=date(2026, 4, 6),
                body_text="Therapy note documents completed therapy and persistent symptoms but does not resolve whether weakness is objective.",
                content_payload={"summary": "Therapy note supports conservative treatment completion but not objective deficit resolution."},
                provenance_metadata={"source_system": "synthetic_rehab_module", "entered_by": "seed_loader"},
                created_at=datetime(2026, 4, 15, 8, 46, 0),
            ),
            SourceDocumentRecord(
                source_document_id=appeal_denial_doc_id,
                case_id=child_case_id,
                document_type=SourceDocumentType.DENIAL_NOTICE,
                title="Synthetic initial denial notice",
                synthetic_identifier="DOC-AP-DENIAL-001",
                document_date=date(2026, 4, 12),
                body_text="Denial notice states insufficient evidence of completed conservative therapy and lack of documented neurologic deficit.",
                content_payload={"summary": "Denial notice cites insufficient therapy documentation and no neurologic deficit evidence."},
                provenance_metadata={"source_system": "synthetic_fax_inbox", "entered_by": "seed_loader"},
                created_at=datetime(2026, 4, 15, 9, 10, 30),
            ),
            SourceDocumentRecord(
                source_document_id=appeal_follow_up_doc_id,
                case_id=child_case_id,
                document_type=SourceDocumentType.CLINIC_NOTE,
                title="Synthetic appeal follow-up clinic note",
                synthetic_identifier="DOC-AP-CLINIC-001",
                document_date=date(2026, 4, 13),
                body_text="Follow-up note reiterates persistent radicular pain after six weeks of therapy and medication, but still no objective motor deficit.",
                content_payload={"summary": "Follow-up note strengthens medical necessity and therapy history for the appeal."},
                provenance_metadata={"source_system": "synthetic_ehr", "entered_by": "seed_loader"},
                created_at=datetime(2026, 4, 15, 9, 11, 0),
            ),
        ],
        policy_snapshots=[
            PolicySnapshotRecord(
                policy_snapshot_id=prior_policy_snapshot_id,
                case_id=parent_case_id,
                case_type=PHASE_1_CASE_TYPE,
                policy_identifier="SYN-LUMBAR-MRI-2026",
                title="Synthetic adult outpatient lumbar MRI policy",
                policy_version="v2026.04",
                effective_date=date(2026, 4, 1),
                created_at=datetime(2026, 4, 15, 9, 2, 0),
            ),
            PolicySnapshotRecord(
                policy_snapshot_id=ready_policy_snapshot_id,
                case_id=ready_case_id,
                case_type=PHASE_1_CASE_TYPE,
                policy_identifier="SYN-LUMBAR-MRI-2026",
                title="Synthetic adult outpatient lumbar MRI policy",
                policy_version="v2026.04",
                effective_date=date(2026, 4, 1),
                created_at=datetime(2026, 4, 15, 8, 32, 0),
            ),
            PolicySnapshotRecord(
                policy_snapshot_id=escalated_policy_snapshot_id,
                case_id=escalated_case_id,
                case_type=PHASE_1_CASE_TYPE,
                policy_identifier="SYN-LUMBAR-MRI-2026",
                title="Synthetic adult outpatient lumbar MRI policy",
                policy_version="v2026.04",
                effective_date=date(2026, 4, 1),
                created_at=datetime(2026, 4, 15, 8, 47, 0),
            ),
            PolicySnapshotRecord(
                policy_snapshot_id=appeal_policy_snapshot_id,
                case_id=child_case_id,
                case_type=PHASE_1_CASE_TYPE,
                policy_identifier="SYN-LUMBAR-MRI-2026",
                title="Synthetic adult outpatient lumbar MRI policy",
                policy_version="v2026.04",
                effective_date=date(2026, 4, 1),
                created_at=datetime(2026, 4, 15, 9, 12, 0),
            ),
        ],
        policy_criteria=[
            PolicyCriterionRecord(
                policy_criterion_id=prior_criterion_duration_id,
                policy_snapshot_id=prior_policy_snapshot_id,
                criterion_order=1,
                criterion_key="lumbar_duration",
                description="Document persistent lumbar symptoms for at least six weeks.",
                created_at=datetime(2026, 4, 15, 9, 2, 10),
            ),
            PolicyCriterionRecord(
                policy_criterion_id=prior_criterion_therapy_id,
                policy_snapshot_id=prior_policy_snapshot_id,
                criterion_order=2,
                criterion_key="conservative_therapy",
                description="Document completed conservative therapy before advanced imaging.",
                created_at=datetime(2026, 4, 15, 9, 2, 20),
            ),
            PolicyCriterionRecord(
                policy_criterion_id=prior_criterion_deficit_id,
                policy_snapshot_id=prior_policy_snapshot_id,
                criterion_order=3,
                criterion_key="neurologic_deficit",
                description="Document objective neurologic deficit or another qualifying escalation factor.",
                created_at=datetime(2026, 4, 15, 9, 2, 30),
            ),
            PolicyCriterionRecord(
                policy_criterion_id=ready_criterion_duration_id,
                policy_snapshot_id=ready_policy_snapshot_id,
                criterion_order=1,
                criterion_key="lumbar_duration",
                description="Document persistent lumbar symptoms for at least six weeks.",
                created_at=datetime(2026, 4, 15, 8, 32, 10),
            ),
            PolicyCriterionRecord(
                policy_criterion_id=ready_criterion_therapy_id,
                policy_snapshot_id=ready_policy_snapshot_id,
                criterion_order=2,
                criterion_key="conservative_therapy",
                description="Document completed conservative therapy before advanced imaging.",
                created_at=datetime(2026, 4, 15, 8, 32, 20),
            ),
            PolicyCriterionRecord(
                policy_criterion_id=ready_criterion_deficit_id,
                policy_snapshot_id=ready_policy_snapshot_id,
                criterion_order=3,
                criterion_key="neurologic_deficit",
                description="Document objective neurologic deficit or another qualifying escalation factor.",
                created_at=datetime(2026, 4, 15, 8, 32, 30),
            ),
            PolicyCriterionRecord(
                policy_criterion_id=escalated_criterion_duration_id,
                policy_snapshot_id=escalated_policy_snapshot_id,
                criterion_order=1,
                criterion_key="lumbar_duration",
                description="Document persistent lumbar symptoms for at least six weeks.",
                created_at=datetime(2026, 4, 15, 8, 47, 10),
            ),
            PolicyCriterionRecord(
                policy_criterion_id=escalated_criterion_therapy_id,
                policy_snapshot_id=escalated_policy_snapshot_id,
                criterion_order=2,
                criterion_key="conservative_therapy",
                description="Document completed conservative therapy before advanced imaging.",
                created_at=datetime(2026, 4, 15, 8, 47, 20),
            ),
            PolicyCriterionRecord(
                policy_criterion_id=escalated_criterion_deficit_id,
                policy_snapshot_id=escalated_policy_snapshot_id,
                criterion_order=3,
                criterion_key="neurologic_deficit",
                description="Document objective neurologic deficit or another qualifying escalation factor.",
                created_at=datetime(2026, 4, 15, 8, 47, 30),
            ),
            PolicyCriterionRecord(
                policy_criterion_id=appeal_criterion_denial_id,
                policy_snapshot_id=appeal_policy_snapshot_id,
                criterion_order=1,
                criterion_key="denial_basis_addressed",
                description="Appeal record addresses each denial rationale with cited documentation.",
                created_at=datetime(2026, 4, 15, 9, 12, 10),
            ),
            PolicyCriterionRecord(
                policy_criterion_id=appeal_criterion_clinical_id,
                policy_snapshot_id=appeal_policy_snapshot_id,
                criterion_order=2,
                criterion_key="clinical_need_restated",
                description="Appeal packet restates ongoing clinical need with current documentation.",
                created_at=datetime(2026, 4, 15, 9, 12, 20),
            ),
            PolicyCriterionRecord(
                policy_criterion_id=appeal_criterion_gap_id,
                policy_snapshot_id=appeal_policy_snapshot_id,
                criterion_order=3,
                criterion_key="remaining_gap_resolution",
                description="Appeal record resolves any remaining evidence gaps identified in the denial.",
                created_at=datetime(2026, 4, 15, 9, 12, 30),
            ),
        ],
        evidence_ledger_entries=[
            EvidenceLedgerEntryRecord(
                evidence_ledger_entry_id=prior_evidence_duration_id,
                case_id=parent_case_id,
                source_document_id=prior_order_doc_id,
                evidence_type=EvidenceType.SYMPTOM_DURATION,
                fact_text="Lumbar pain with radicular symptoms has persisted for eight weeks.",
                normalized_value={"weeks": 8},
                provenance_locator="body:sentence_1",
                is_verified=True,
                created_at=datetime(2026, 4, 15, 9, 3, 0),
            ),
            EvidenceLedgerEntryRecord(
                evidence_ledger_entry_id=prior_evidence_therapy_id,
                case_id=parent_case_id,
                source_document_id=prior_therapy_doc_id,
                evidence_type=EvidenceType.CONSERVATIVE_THERAPY,
                fact_text="Completed supervised physical therapy and NSAID trial with limited improvement.",
                normalized_value={"therapy_weeks": 6, "nsaid_trial": True},
                provenance_locator="section:assessment",
                is_verified=True,
                created_at=datetime(2026, 4, 15, 9, 3, 30),
            ),
            EvidenceLedgerEntryRecord(
                evidence_ledger_entry_id=ready_evidence_duration_id,
                case_id=ready_case_id,
                source_document_id=ready_order_doc_id,
                evidence_type=EvidenceType.SYMPTOM_DURATION,
                fact_text="Lumbar pain with radicular symptoms has persisted for seven weeks.",
                normalized_value={"weeks": 7},
                provenance_locator="body:sentence_1",
                is_verified=True,
                created_at=datetime(2026, 4, 15, 8, 33, 0),
            ),
            EvidenceLedgerEntryRecord(
                evidence_ledger_entry_id=ready_evidence_therapy_id,
                case_id=ready_case_id,
                source_document_id=ready_therapy_doc_id,
                evidence_type=EvidenceType.CONSERVATIVE_THERAPY,
                fact_text="Completed supervised physical therapy and home exercise program without sufficient improvement.",
                normalized_value={"therapy_weeks": 6, "home_exercise_program": True},
                provenance_locator="section:assessment",
                is_verified=True,
                created_at=datetime(2026, 4, 15, 8, 33, 30),
            ),
            EvidenceLedgerEntryRecord(
                evidence_ledger_entry_id=ready_evidence_deficit_id,
                case_id=ready_case_id,
                source_document_id=ready_order_doc_id,
                evidence_type=EvidenceType.NEUROLOGIC_DEFICIT,
                fact_text="Exam documents mild right dorsiflexion weakness consistent with objective neurologic deficit.",
                normalized_value={"motor_weakness": True, "side": "right"},
                provenance_locator="body:sentence_2",
                is_verified=True,
                created_at=datetime(2026, 4, 15, 8, 33, 45),
            ),
            EvidenceLedgerEntryRecord(
                evidence_ledger_entry_id=escalated_evidence_duration_id,
                case_id=escalated_case_id,
                source_document_id=escalated_order_doc_id,
                evidence_type=EvidenceType.SYMPTOM_DURATION,
                fact_text="Lumbar pain symptoms have persisted for nine weeks.",
                normalized_value={"weeks": 9},
                provenance_locator="body:sentence_1",
                is_verified=True,
                created_at=datetime(2026, 4, 15, 8, 48, 0),
            ),
            EvidenceLedgerEntryRecord(
                evidence_ledger_entry_id=escalated_evidence_therapy_id,
                case_id=escalated_case_id,
                source_document_id=escalated_therapy_doc_id,
                evidence_type=EvidenceType.CONSERVATIVE_THERAPY,
                fact_text="Completed supervised physical therapy and NSAID trial without sufficient improvement.",
                normalized_value={"therapy_weeks": 6, "nsaid_trial": True},
                provenance_locator="section:assessment",
                is_verified=True,
                created_at=datetime(2026, 4, 15, 8, 48, 30),
            ),
            EvidenceLedgerEntryRecord(
                evidence_ledger_entry_id=escalated_evidence_deficit_id,
                case_id=escalated_case_id,
                source_document_id=escalated_order_doc_id,
                evidence_type=EvidenceType.NEUROLOGIC_DEFICIT,
                fact_text="Intermittent weakness complaints are described, but the exam is inconclusive.",
                normalized_value={"motor_weakness": "uncertain"},
                provenance_locator="body:sentence_2",
                is_verified=True,
                created_at=datetime(2026, 4, 15, 8, 48, 45),
            ),
            EvidenceLedgerEntryRecord(
                evidence_ledger_entry_id=appeal_evidence_denial_id,
                case_id=child_case_id,
                source_document_id=appeal_denial_doc_id,
                evidence_type=EvidenceType.DENIAL_RATIONALE,
                fact_text="Denial cites missing therapy support and lack of neurologic deficit documentation.",
                normalized_value={"reasons": ["therapy_support", "neurologic_deficit"]},
                provenance_locator="page:1",
                is_verified=True,
                created_at=datetime(2026, 4, 15, 9, 13, 0),
            ),
            EvidenceLedgerEntryRecord(
                evidence_ledger_entry_id=appeal_evidence_clinical_id,
                case_id=child_case_id,
                source_document_id=appeal_follow_up_doc_id,
                evidence_type=EvidenceType.MEDICAL_NECESSITY,
                fact_text="Follow-up documentation restates persistent radicular pain after therapy and medication.",
                normalized_value={"persistent_radicular_pain": True, "therapy_completed": True},
                provenance_locator="body:sentence_1",
                is_verified=True,
                created_at=datetime(2026, 4, 15, 9, 13, 30),
            ),
        ],
        case_criterion_assessments=[
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-prior-duration-001",
                case_id=parent_case_id,
                policy_criterion_id=prior_criterion_duration_id,
                criterion_status=CriterionStatus.SATISFIED,
                rationale_summary="Order note documents symptoms for eight weeks.",
                requires_escalation=False,
                created_at=datetime(2026, 4, 15, 9, 4, 30),
            ),
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-prior-therapy-001",
                case_id=parent_case_id,
                policy_criterion_id=prior_criterion_therapy_id,
                criterion_status=CriterionStatus.SATISFIED,
                rationale_summary="Therapy note documents supervised physical therapy and NSAID trial.",
                requires_escalation=False,
                created_at=datetime(2026, 4, 15, 9, 4, 40),
            ),
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-prior-deficit-001",
                case_id=parent_case_id,
                policy_criterion_id=prior_criterion_deficit_id,
                criterion_status=CriterionStatus.MISSING_EVIDENCE,
                rationale_summary="No source document establishes a qualifying neurologic deficit.",
                requires_escalation=True,
                created_at=datetime(2026, 4, 15, 9, 4, 50),
            ),
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-prior-ready-duration-001",
                case_id=ready_case_id,
                policy_criterion_id=ready_criterion_duration_id,
                criterion_status=CriterionStatus.SATISFIED,
                rationale_summary="Order note documents symptoms for seven weeks.",
                requires_escalation=False,
                created_at=datetime(2026, 4, 15, 8, 34, 30),
            ),
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-prior-ready-therapy-001",
                case_id=ready_case_id,
                policy_criterion_id=ready_criterion_therapy_id,
                criterion_status=CriterionStatus.SATISFIED,
                rationale_summary="Therapy note documents completed conservative therapy.",
                requires_escalation=False,
                created_at=datetime(2026, 4, 15, 8, 34, 40),
            ),
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-prior-ready-deficit-001",
                case_id=ready_case_id,
                policy_criterion_id=ready_criterion_deficit_id,
                criterion_status=CriterionStatus.SATISFIED,
                rationale_summary="Order note documents focal dorsiflexion weakness.",
                requires_escalation=False,
                created_at=datetime(2026, 4, 15, 8, 34, 50),
            ),
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-prior-escalated-duration-001",
                case_id=escalated_case_id,
                policy_criterion_id=escalated_criterion_duration_id,
                criterion_status=CriterionStatus.SATISFIED,
                rationale_summary="Order note documents symptoms for nine weeks.",
                requires_escalation=False,
                created_at=datetime(2026, 4, 15, 8, 49, 30),
            ),
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-prior-escalated-therapy-001",
                case_id=escalated_case_id,
                policy_criterion_id=escalated_criterion_therapy_id,
                criterion_status=CriterionStatus.SATISFIED,
                rationale_summary="Therapy note documents completed conservative therapy.",
                requires_escalation=False,
                created_at=datetime(2026, 4, 15, 8, 49, 40),
            ),
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-prior-escalated-deficit-001",
                case_id=escalated_case_id,
                policy_criterion_id=escalated_criterion_deficit_id,
                criterion_status=CriterionStatus.UNRESOLVED,
                rationale_summary="Documentation describes weakness complaints but does not resolve whether a qualifying objective deficit exists.",
                requires_escalation=True,
                created_at=datetime(2026, 4, 15, 8, 49, 50),
            ),
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-appeal-denial-001",
                case_id=child_case_id,
                policy_criterion_id=appeal_criterion_denial_id,
                criterion_status=CriterionStatus.SATISFIED,
                rationale_summary="Appeal case includes the denial rationale and supporting follow-up documentation.",
                requires_escalation=False,
                created_at=datetime(2026, 4, 15, 9, 14, 30),
            ),
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-appeal-clinical-001",
                case_id=child_case_id,
                policy_criterion_id=appeal_criterion_clinical_id,
                criterion_status=CriterionStatus.SATISFIED,
                rationale_summary="Follow-up clinic note restates ongoing clinical need after failed conservative therapy.",
                requires_escalation=False,
                created_at=datetime(2026, 4, 15, 9, 14, 40),
            ),
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-appeal-gap-001",
                case_id=child_case_id,
                policy_criterion_id=appeal_criterion_gap_id,
                criterion_status=CriterionStatus.UNRESOLVED,
                rationale_summary="Appeal record still lacks objective neurologic deficit evidence despite addressing the denial narrative.",
                requires_escalation=True,
                created_at=datetime(2026, 4, 15, 9, 14, 50),
            ),
        ],
        criterion_assessment_evidence_links=[
            CriterionAssessmentEvidenceLinkRecord(
                criterion_assessment_evidence_link_id="assessment-evidence-link-prior-duration-001",
                case_criterion_assessment_id="assessment-prior-duration-001",
                evidence_ledger_entry_id=prior_evidence_duration_id,
                created_at=datetime(2026, 4, 15, 9, 4, 31),
            ),
            CriterionAssessmentEvidenceLinkRecord(
                criterion_assessment_evidence_link_id="assessment-evidence-link-prior-therapy-001",
                case_criterion_assessment_id="assessment-prior-therapy-001",
                evidence_ledger_entry_id=prior_evidence_therapy_id,
                created_at=datetime(2026, 4, 15, 9, 4, 41),
            ),
            CriterionAssessmentEvidenceLinkRecord(
                criterion_assessment_evidence_link_id="assessment-evidence-link-prior-ready-duration-001",
                case_criterion_assessment_id="assessment-prior-ready-duration-001",
                evidence_ledger_entry_id=ready_evidence_duration_id,
                created_at=datetime(2026, 4, 15, 8, 34, 31),
            ),
            CriterionAssessmentEvidenceLinkRecord(
                criterion_assessment_evidence_link_id="assessment-evidence-link-prior-ready-therapy-001",
                case_criterion_assessment_id="assessment-prior-ready-therapy-001",
                evidence_ledger_entry_id=ready_evidence_therapy_id,
                created_at=datetime(2026, 4, 15, 8, 34, 41),
            ),
            CriterionAssessmentEvidenceLinkRecord(
                criterion_assessment_evidence_link_id="assessment-evidence-link-prior-ready-deficit-001",
                case_criterion_assessment_id="assessment-prior-ready-deficit-001",
                evidence_ledger_entry_id=ready_evidence_deficit_id,
                created_at=datetime(2026, 4, 15, 8, 34, 51),
            ),
            CriterionAssessmentEvidenceLinkRecord(
                criterion_assessment_evidence_link_id="assessment-evidence-link-prior-escalated-duration-001",
                case_criterion_assessment_id="assessment-prior-escalated-duration-001",
                evidence_ledger_entry_id=escalated_evidence_duration_id,
                created_at=datetime(2026, 4, 15, 8, 49, 31),
            ),
            CriterionAssessmentEvidenceLinkRecord(
                criterion_assessment_evidence_link_id="assessment-evidence-link-prior-escalated-therapy-001",
                case_criterion_assessment_id="assessment-prior-escalated-therapy-001",
                evidence_ledger_entry_id=escalated_evidence_therapy_id,
                created_at=datetime(2026, 4, 15, 8, 49, 41),
            ),
            CriterionAssessmentEvidenceLinkRecord(
                criterion_assessment_evidence_link_id="assessment-evidence-link-prior-escalated-deficit-001",
                case_criterion_assessment_id="assessment-prior-escalated-deficit-001",
                evidence_ledger_entry_id=escalated_evidence_deficit_id,
                created_at=datetime(2026, 4, 15, 8, 49, 51),
            ),
            CriterionAssessmentEvidenceLinkRecord(
                criterion_assessment_evidence_link_id="assessment-evidence-link-appeal-denial-001",
                case_criterion_assessment_id="assessment-appeal-denial-001",
                evidence_ledger_entry_id=appeal_evidence_denial_id,
                created_at=datetime(2026, 4, 15, 9, 14, 31),
            ),
            CriterionAssessmentEvidenceLinkRecord(
                criterion_assessment_evidence_link_id="assessment-evidence-link-appeal-clinical-001",
                case_criterion_assessment_id="assessment-appeal-clinical-001",
                evidence_ledger_entry_id=appeal_evidence_clinical_id,
                created_at=datetime(2026, 4, 15, 9, 14, 41),
            ),
            CriterionAssessmentEvidenceLinkRecord(
                criterion_assessment_evidence_link_id="assessment-evidence-link-appeal-gap-001",
                case_criterion_assessment_id="assessment-appeal-gap-001",
                evidence_ledger_entry_id=appeal_evidence_denial_id,
                created_at=datetime(2026, 4, 15, 9, 14, 51),
            ),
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
                payload={"summary": "Synthetic fact package version linked to the blocked prior-auth case.", "version_number": 1},
                created_at=datetime(2026, 4, 15, 9, 5, 0),
            ),
            AuditEventRecord(
                audit_event_id="audit-case-created-ready-001",
                case_id=ready_case_id,
                artifact_id=None,
                artifact_version_id=None,
                event_type=AuditEventType.CASE_CREATED,
                actor_type=ActorType.SEED_LOADER,
                payload={"summary": "Synthetic ready-path prior-auth case created.", "workflow_family": "prior_auth_preparation"},
                created_at=datetime(2026, 4, 15, 8, 30, 0),
            ),
            AuditEventRecord(
                audit_event_id="audit-case-created-escalated-001",
                case_id=escalated_case_id,
                artifact_id=None,
                artifact_version_id=None,
                event_type=AuditEventType.CASE_CREATED,
                actor_type=ActorType.SEED_LOADER,
                payload={"summary": "Synthetic escalated prior-auth case created.", "workflow_family": "prior_auth_preparation"},
                created_at=datetime(2026, 4, 15, 8, 45, 0),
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
