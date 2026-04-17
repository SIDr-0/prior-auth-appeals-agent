from collections.abc import Iterator

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.application.case_detail import get_case_detail
from app.application.prior_auth_evaluation import evaluate_prior_auth_case
from app.domain.control_types import AuditEventType, CriterionStatus, EvidenceType
from app.main import create_app
from app.persistence.database import get_db_session
from app.persistence.dev_seed_loader import load_dev_synthetic_header_seed
from app.persistence.models import (
    ArtifactVersionRecord,
    AuditEventRecord,
    CaseCriterionAssessmentRecord,
    CriterionAssessmentEvidenceLinkRecord,
    EvidenceLedgerEntryRecord,
    PriorAuthMissingEvidenceSummaryRecord,
    PriorAuthReadinessSummaryRecord,
)


def create_seeded_session_factory() -> tuple[sessionmaker, object]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection: object, connection_record: object) -> None:
        del connection_record
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    load_dev_synthetic_header_seed(target_engine=engine, session_factory=test_session)
    return test_session, engine


def test_prior_auth_evaluation_ready_path_creates_canonical_readiness_artifact() -> None:
    test_session, _ = create_seeded_session_factory()

    with test_session() as session:
        result = evaluate_prior_auth_case(session, "case-prior-auth-ready-001")
        detail = get_case_detail(session, "case-prior-auth-ready-001")

        assert result.outcome.value == "ready"
        assert result.stop_state is None
        assert result.readiness_summary is not None
        assert result.readiness_summary.satisfied_criteria_count == 3
        assert result.missing_evidence_summary is None
        assert detail is not None
        assert detail.current_prior_auth_evaluation_outcome == "ready"
        assert detail.current_readiness_summary is not None
        assert detail.current_missing_evidence_summary is None


def test_prior_auth_evaluation_blocked_missing_evidence_path_creates_blocked_summary() -> None:
    test_session, _ = create_seeded_session_factory()

    with test_session() as session:
        result = evaluate_prior_auth_case(session, "case-prior-auth-001")

        assert result.outcome.value == "blocked_missing_evidence"
        assert result.stop_state.value == "blocked_non_terminal"
        assert result.readiness_summary is None
        assert result.missing_evidence_summary is not None
        assert result.missing_evidence_summary.blocking_criteria_count == 1
        assert result.missing_evidence_summary.criteria[0].criterion_key == "neurologic_deficit"


def test_prior_auth_evaluation_escalation_path_does_not_create_ready_artifact() -> None:
    test_session, _ = create_seeded_session_factory()

    with test_session() as session:
        result = evaluate_prior_auth_case(session, "case-prior-auth-escalated-001")
        detail = get_case_detail(session, "case-prior-auth-escalated-001")

        assert result.outcome.value == "escalated"
        assert result.stop_state.value == "escalation_required"
        assert result.readiness_summary is None
        assert result.missing_evidence_summary is None
        assert detail is not None
        assert detail.current_prior_auth_evaluation_outcome == "escalated"
        assert detail.current_readiness_summary is None


def test_prior_auth_evaluation_rerun_supersedes_prior_current_version() -> None:
    test_session, _ = create_seeded_session_factory()

    with test_session() as session:
        blocked_result = evaluate_prior_auth_case(session, "case-prior-auth-001")
        blocked_version_id = blocked_result.missing_evidence_summary.artifact_version_id

        session.add(
            EvidenceLedgerEntryRecord(
                evidence_ledger_entry_id="evidence-prior-deficit-001",
                case_id="case-prior-auth-001",
                source_document_id="source-document-prior-order-001",
                evidence_type=EvidenceType.NEUROLOGIC_DEFICIT,
                fact_text="Updated documentation now states mild left foot dorsiflexion weakness.",
                normalized_value={"motor_weakness": True, "side": "left"},
                provenance_locator="body:sentence_2",
                is_verified=True,
            )
        )
        assessment = session.scalar(
            select(CaseCriterionAssessmentRecord).where(
                CaseCriterionAssessmentRecord.case_criterion_assessment_id == "assessment-prior-deficit-001"
            )
        )
        assert assessment is not None
        assessment.criterion_status = CriterionStatus.SATISFIED
        assessment.requires_escalation = False
        assessment.rationale_summary = "Updated note now documents focal dorsiflexion weakness."
        session.flush()
        session.add(
            CriterionAssessmentEvidenceLinkRecord(
                criterion_assessment_evidence_link_id="assessment-evidence-link-prior-deficit-001",
                case_criterion_assessment_id="assessment-prior-deficit-001",
                evidence_ledger_entry_id="evidence-prior-deficit-001",
            )
        )
        session.commit()

        ready_result = evaluate_prior_auth_case(session, "case-prior-auth-001")
        detail = get_case_detail(session, "case-prior-auth-001")
        superseded_version = session.scalar(
            select(ArtifactVersionRecord).where(
                ArtifactVersionRecord.artifact_version_id == blocked_version_id
            )
        )

        assert ready_result.outcome.value == "ready"
        assert ready_result.readiness_summary is not None
        assert superseded_version is not None
        assert superseded_version.lifecycle_status.value == "superseded"
        assert detail is not None
        assert detail.current_prior_auth_evaluation_outcome == "ready"
        assert detail.current_missing_evidence_summary is None
        assert detail.current_readiness_summary is not None


def test_prior_auth_evaluation_creates_expected_audit_events() -> None:
    test_session, _ = create_seeded_session_factory()

    with test_session() as session:
        evaluate_prior_auth_case(session, "case-prior-auth-ready-001")
        events = session.scalars(
            select(AuditEventRecord)
            .where(AuditEventRecord.case_id == "case-prior-auth-ready-001")
            .order_by(AuditEventRecord.created_at.asc(), AuditEventRecord.audit_event_id.asc())
        ).all()

        event_types = [event.event_type for event in events]
        assert AuditEventType.PRIOR_AUTH_EVALUATION_REQUESTED in event_types
        assert AuditEventType.PRIOR_AUTH_EVALUATION_READY in event_types
        assert AuditEventType.ARTIFACT_VERSION_CREATED in event_types


def test_prior_auth_evaluation_route_rejects_appeal_cases() -> None:
    test_session, _ = create_seeded_session_factory()
    app = create_app()

    def override_get_db_session() -> Iterator[object]:
        session = test_session()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db_session] = override_get_db_session

    with TestClient(app) as client:
        response = client.post("/cases/case-appeal-001/prior-auth/evaluate")

    app.dependency_overrides.clear()

    assert response.status_code == 409
    assert response.json()["detail"] == "Prior-auth evaluation endpoint only supports prior-auth workflow-family cases"


def test_prior_auth_evaluation_persists_typed_summary_rows() -> None:
    test_session, _ = create_seeded_session_factory()

    with test_session() as session:
        evaluate_prior_auth_case(session, "case-prior-auth-ready-001")
        evaluate_prior_auth_case(session, "case-prior-auth-001")

        readiness_rows = session.scalars(select(PriorAuthReadinessSummaryRecord)).all()
        missing_rows = session.scalars(select(PriorAuthMissingEvidenceSummaryRecord)).all()

        assert len(readiness_rows) == 1
        assert readiness_rows[0].outcome.value == "ready"
        assert len(missing_rows) == 1
        assert missing_rows[0].outcome.value == "blocked_missing_evidence"
