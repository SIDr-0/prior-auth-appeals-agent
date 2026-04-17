from datetime import date

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, StatementError
from sqlalchemy.orm import sessionmaker

from app.domain.control_types import (
    CaseWorkflowState,
    CriterionStatus,
    EvidenceType,
    ReviewStatus,
    SourceDocumentType,
    StopStateCategory,
    WorkflowFamily,
)
from app.persistence.base import Base
from app.persistence.database import create_engine_from_url
from app.persistence.models import (
    PHASE_1_CASE_TYPE,
    CaseCriterionAssessmentRecord,
    CaseHeaderRecord,
    CriterionAssessmentEvidenceLinkRecord,
    EvidenceLedgerEntryRecord,
    PolicyCriterionRecord,
    PolicySnapshotRecord,
    SourceDocumentRecord,
)
from app.persistence.synthetic_seed import build_synthetic_header_seed


def create_test_session() -> sessionmaker:
    engine = create_engine_from_url("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False)


def insert_case(session: object, case_id: str, parent_case_id: str | None = None) -> None:
    session.add(
        CaseHeaderRecord(
            case_id=case_id,
            parent_case_id=parent_case_id,
            case_type=PHASE_1_CASE_TYPE,
            workflow_family=(
                WorkflowFamily.PRIOR_AUTH_PREPARATION
                if parent_case_id is None
                else WorkflowFamily.FIRST_LEVEL_APPEAL_PREPARATION
            ),
            case_state=(
                CaseWorkflowState.PRIOR_AUTH_PREP_IN_PROGRESS
                if parent_case_id is None
                else CaseWorkflowState.APPEAL_PREP_IN_PROGRESS
            ),
            stop_state=StopStateCategory.REVIEWER_REMEDIABLE if parent_case_id is None else None,
            review_status=ReviewStatus.UNDER_REVIEW,
        )
    )
    session.commit()


def test_policy_snapshot_and_criteria_persist_for_phase_one_case_type() -> None:
    test_session = create_test_session()

    with test_session() as session:
        insert_case(session, "case-policy-001")
        session.add(
            PolicySnapshotRecord(
                policy_snapshot_id="policy-snapshot-001",
                case_id="case-policy-001",
                case_type=PHASE_1_CASE_TYPE,
                policy_identifier="SYN-LUMBAR-MRI-2026",
                title="Synthetic lumbar MRI policy",
                policy_version="v2026.04",
                effective_date=date(2026, 4, 1),
            )
        )
        session.commit()
        session.add_all(
            [
                PolicyCriterionRecord(
                    policy_criterion_id="policy-criterion-001",
                    policy_snapshot_id="policy-snapshot-001",
                    criterion_order=1,
                    criterion_key="criterion_one",
                    description="First criterion.",
                ),
                PolicyCriterionRecord(
                    policy_criterion_id="policy-criterion-002",
                    policy_snapshot_id="policy-snapshot-001",
                    criterion_order=2,
                    criterion_key="criterion_two",
                    description="Second criterion.",
                ),
            ]
        )
        session.commit()

    with test_session() as session:
        snapshot = session.scalar(
            select(PolicySnapshotRecord).where(
                PolicySnapshotRecord.policy_snapshot_id == "policy-snapshot-001"
            )
        )
        criteria = session.scalars(
            select(PolicyCriterionRecord).order_by(PolicyCriterionRecord.criterion_order.asc())
        ).all()

        assert snapshot is not None
        assert snapshot.case_type == PHASE_1_CASE_TYPE
        assert [criterion.criterion_key for criterion in criteria] == [
            "criterion_one",
            "criterion_two",
        ]


def test_evidence_ledger_preserves_source_document_provenance() -> None:
    test_session = create_test_session()

    with test_session() as session:
        insert_case(session, "case-evidence-001")
        session.add(
            SourceDocumentRecord(
                source_document_id="source-document-001",
                case_id="case-evidence-001",
                document_type=SourceDocumentType.CLINIC_NOTE,
                title="Synthetic clinic note",
                synthetic_identifier="DOC-001",
                document_date=date(2026, 4, 10),
                body_text="Persistent symptoms documented.",
                content_payload={"summary": "Clinic note documents persistent symptoms."},
                provenance_metadata={"source_system": "synthetic_ehr"},
            )
        )
        session.commit()
        session.add(
            EvidenceLedgerEntryRecord(
                evidence_ledger_entry_id="evidence-001",
                case_id="case-evidence-001",
                source_document_id="source-document-001",
                evidence_type=EvidenceType.SYMPTOM_DURATION,
                fact_text="Symptoms have persisted for seven weeks.",
                normalized_value={"weeks": 7},
                provenance_locator="body:sentence_1",
                is_verified=True,
            )
        )
        session.commit()

    with test_session() as session:
        entry = session.scalar(
            select(EvidenceLedgerEntryRecord).where(
                EvidenceLedgerEntryRecord.evidence_ledger_entry_id == "evidence-001"
            )
        )

        assert entry is not None
        assert entry.source_document_id == "source-document-001"
        assert entry.provenance_locator == "body:sentence_1"
        assert entry.evidence_type == EvidenceType.SYMPTOM_DURATION


def test_case_criterion_assessment_links_to_evidence_ledger_entries() -> None:
    test_session = create_test_session()

    with test_session() as session:
        insert_case(session, "case-assessment-001")
        session.add(
            SourceDocumentRecord(
                source_document_id="source-document-002",
                case_id="case-assessment-001",
                document_type=SourceDocumentType.ORDER_NOTE,
                title="Synthetic order note",
                synthetic_identifier="DOC-002",
                document_date=date(2026, 4, 10),
                body_text="Order note text.",
                content_payload={"summary": "Order note summary."},
                provenance_metadata={"source_system": "synthetic_ehr"},
            )
        )
        session.add(
            PolicySnapshotRecord(
                policy_snapshot_id="policy-snapshot-002",
                case_id="case-assessment-001",
                case_type=PHASE_1_CASE_TYPE,
                policy_identifier="SYN-LUMBAR-MRI-2026",
                title="Synthetic lumbar MRI policy",
                policy_version="v2026.04",
                effective_date=date(2026, 4, 1),
            )
        )
        session.commit()
        session.add(
            PolicyCriterionRecord(
                policy_criterion_id="policy-criterion-003",
                policy_snapshot_id="policy-snapshot-002",
                criterion_order=1,
                criterion_key="duration",
                description="Document prolonged symptoms.",
            )
        )
        session.commit()
        session.add(
            EvidenceLedgerEntryRecord(
                evidence_ledger_entry_id="evidence-002",
                case_id="case-assessment-001",
                source_document_id="source-document-002",
                evidence_type=EvidenceType.SYMPTOM_DURATION,
                fact_text="Symptoms persisted for eight weeks.",
                normalized_value={"weeks": 8},
                provenance_locator="body:sentence_1",
                is_verified=True,
            )
        )
        session.commit()
        session.add(
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-001",
                case_id="case-assessment-001",
                policy_criterion_id="policy-criterion-003",
                criterion_status=CriterionStatus.SATISFIED,
                rationale_summary="Criterion is supported by the order note.",
                requires_escalation=False,
            )
        )
        session.commit()
        session.add(
            CriterionAssessmentEvidenceLinkRecord(
                criterion_assessment_evidence_link_id="link-001",
                case_criterion_assessment_id="assessment-001",
                evidence_ledger_entry_id="evidence-002",
            )
        )
        session.commit()

    with test_session() as session:
        link = session.scalar(
            select(CriterionAssessmentEvidenceLinkRecord).where(
                CriterionAssessmentEvidenceLinkRecord.criterion_assessment_evidence_link_id
                == "link-001"
            )
        )

        assert link is not None
        assert link.case_criterion_assessment_id == "assessment-001"
        assert link.evidence_ledger_entry_id == "evidence-002"


def test_case_criterion_assessment_rejects_invalid_locked_status_value() -> None:
    test_session = create_test_session()

    with test_session() as session:
        insert_case(session, "case-invalid-status-001")
        session.add(
            PolicySnapshotRecord(
                policy_snapshot_id="policy-snapshot-invalid",
                case_id="case-invalid-status-001",
                case_type=PHASE_1_CASE_TYPE,
                policy_identifier="SYN-LUMBAR-MRI-2026",
                title="Synthetic lumbar MRI policy",
                policy_version="v2026.04",
                effective_date=date(2026, 4, 1),
            )
        )
        session.commit()
        session.add(
            PolicyCriterionRecord(
                policy_criterion_id="policy-criterion-invalid",
                policy_snapshot_id="policy-snapshot-invalid",
                criterion_order=1,
                criterion_key="invalid_status_test",
                description="Criterion for enum enforcement.",
            )
        )
        session.commit()
        session.add(
            CaseCriterionAssessmentRecord(
                case_criterion_assessment_id="assessment-invalid-status",
                case_id="case-invalid-status-001",
                policy_criterion_id="policy-criterion-invalid",
                criterion_status="approved",  # type: ignore[arg-type]
                rationale_summary="Should fail.",
                requires_escalation=False,
            )
        )

        with pytest.raises((IntegrityError, StatementError, ValueError)):
            session.commit()


def test_synthetic_seed_truth_layer_is_internally_consistent_for_appeal_lineage() -> None:
    synthetic_seed = build_synthetic_header_seed()

    policy_snapshots_by_case = {snapshot.case_id: snapshot for snapshot in synthetic_seed.policy_snapshots}
    source_documents_by_case = {}
    for document in synthetic_seed.source_documents:
        source_documents_by_case.setdefault(document.case_id, []).append(document)
    evidence_ids = {entry.evidence_ledger_entry_id for entry in synthetic_seed.evidence_ledger_entries}

    appeal_case = next(case for case in synthetic_seed.case_headers if case.case_id == "case-appeal-001")

    assert appeal_case.parent_case_id == "case-prior-auth-001"
    assert policy_snapshots_by_case["case-prior-auth-001"].policy_identifier == "SYN-LUMBAR-MRI-2026"
    assert policy_snapshots_by_case["case-appeal-001"].policy_identifier == "SYN-LUMBAR-MRI-2026"
    assert any(
        document.document_type == SourceDocumentType.DENIAL_NOTICE
        for document in source_documents_by_case["case-appeal-001"]
    )
    assert {
        assessment.policy_criterion_id
        for assessment in synthetic_seed.case_criterion_assessments
        if assessment.case_id == "case-appeal-001"
    } == {
        "policy-criterion-appeal-denial",
        "policy-criterion-appeal-clinical",
        "policy-criterion-appeal-gap",
    }
    assert all(
        link.evidence_ledger_entry_id in evidence_ids
        for link in synthetic_seed.criterion_assessment_evidence_links
    )
