from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.persistence.dev_seed_loader import load_dev_synthetic_header_seed
from app.persistence.models import (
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


def create_test_sqlite_engine() -> tuple[object, sessionmaker]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    return engine, test_session


def test_dev_seed_loader_creates_expected_synthetic_control_records() -> None:
    engine, test_session = create_test_sqlite_engine()

    load_summary = load_dev_synthetic_header_seed(
        target_engine=engine,
        session_factory=test_session,
    )

    with test_session() as session:
        case_headers = session.scalars(select(CaseHeaderRecord).order_by(CaseHeaderRecord.case_id.asc())).all()
        artifact_headers = session.scalars(select(ArtifactHeaderRecord).order_by(ArtifactHeaderRecord.artifact_id.asc())).all()
        artifact_versions = session.scalars(select(ArtifactVersionRecord).order_by(ArtifactVersionRecord.artifact_version_id.asc())).all()
        intake_payloads = session.scalars(select(LumbarSpineMriIntakeRecord).order_by(LumbarSpineMriIntakeRecord.case_id.asc())).all()
        source_documents = session.scalars(select(SourceDocumentRecord).order_by(SourceDocumentRecord.source_document_id.asc())).all()
        policy_snapshots = session.scalars(select(PolicySnapshotRecord).order_by(PolicySnapshotRecord.policy_snapshot_id.asc())).all()
        policy_criteria = session.scalars(select(PolicyCriterionRecord).order_by(PolicyCriterionRecord.policy_criterion_id.asc())).all()
        evidence_ledger_entries = session.scalars(select(EvidenceLedgerEntryRecord).order_by(EvidenceLedgerEntryRecord.evidence_ledger_entry_id.asc())).all()
        case_criterion_assessments = session.scalars(select(CaseCriterionAssessmentRecord).order_by(CaseCriterionAssessmentRecord.case_criterion_assessment_id.asc())).all()
        criterion_assessment_evidence_links = session.scalars(select(CriterionAssessmentEvidenceLinkRecord).order_by(CriterionAssessmentEvidenceLinkRecord.criterion_assessment_evidence_link_id.asc())).all()
        audit_events = session.scalars(select(AuditEventRecord).order_by(AuditEventRecord.created_at.asc())).all()

        assert load_summary.case_header_count == 4
        assert load_summary.artifact_header_count == 7
        assert load_summary.artifact_version_count == 7
        assert load_summary.intake_payload_count == 3
        assert load_summary.source_document_count == 8
        assert load_summary.policy_snapshot_count == 4
        assert load_summary.policy_criterion_count == 12
        assert load_summary.evidence_ledger_entry_count == 10
        assert load_summary.case_criterion_assessment_count == 12
        assert load_summary.criterion_assessment_evidence_link_count == 11
        assert load_summary.audit_event_count == 6
        assert len(case_headers) == 4
        assert len(artifact_headers) == 7
        assert len(artifact_versions) == 7
        assert len(intake_payloads) == 3
        assert len(source_documents) == 8
        assert len(policy_snapshots) == 4
        assert len(policy_criteria) == 12
        assert len(evidence_ledger_entries) == 10
        assert len(case_criterion_assessments) == 12
        assert len(criterion_assessment_evidence_links) == 11
        assert len(audit_events) == 6
        assert case_headers[0].case_id == "case-appeal-001"
        assert case_headers[0].parent_case_id == "case-prior-auth-001"
        assert intake_payloads[0].case_id == "case-prior-auth-001"


def test_dev_seed_loader_reruns_deterministically() -> None:
    engine, test_session = create_test_sqlite_engine()

    first_load_summary = load_dev_synthetic_header_seed(target_engine=engine, session_factory=test_session)
    second_load_summary = load_dev_synthetic_header_seed(target_engine=engine, session_factory=test_session)

    with test_session() as session:
        assert first_load_summary == second_load_summary
        assert len(session.scalars(select(CaseHeaderRecord)).all()) == 4
        assert len(session.scalars(select(ArtifactHeaderRecord)).all()) == 7
        assert len(session.scalars(select(ArtifactVersionRecord)).all()) == 7
        assert len(session.scalars(select(LumbarSpineMriIntakeRecord)).all()) == 3
        assert len(session.scalars(select(SourceDocumentRecord)).all()) == 8
        assert len(session.scalars(select(PolicySnapshotRecord)).all()) == 4
        assert len(session.scalars(select(PolicyCriterionRecord)).all()) == 12
        assert len(session.scalars(select(EvidenceLedgerEntryRecord)).all()) == 10
        assert len(session.scalars(select(CaseCriterionAssessmentRecord)).all()) == 12
        assert len(session.scalars(select(CriterionAssessmentEvidenceLinkRecord)).all()) == 11
        assert len(session.scalars(select(AuditEventRecord)).all()) == 6
