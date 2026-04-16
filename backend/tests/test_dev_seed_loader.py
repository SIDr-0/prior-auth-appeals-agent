from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.persistence.dev_seed_loader import load_dev_synthetic_header_seed
from app.persistence.models import (
    ArtifactHeaderRecord,
    ArtifactVersionRecord,
    AuditEventRecord,
    CaseHeaderRecord,
    LumbarSpineMriIntakeRecord,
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
        audit_events = session.scalars(select(AuditEventRecord).order_by(AuditEventRecord.created_at.asc())).all()

        assert load_summary.case_header_count == 2
        assert load_summary.artifact_header_count == 4
        assert load_summary.artifact_version_count == 4
        assert load_summary.intake_payload_count == 1
        assert load_summary.audit_event_count == 4
        assert len(case_headers) == 2
        assert len(artifact_headers) == 4
        assert len(artifact_versions) == 4
        assert len(intake_payloads) == 1
        assert len(audit_events) == 4
        assert case_headers[0].case_id == "case-appeal-001"
        assert case_headers[0].parent_case_id == "case-prior-auth-001"
        assert intake_payloads[0].case_id == "case-prior-auth-001"


def test_dev_seed_loader_reruns_deterministically() -> None:
    engine, test_session = create_test_sqlite_engine()

    first_load_summary = load_dev_synthetic_header_seed(target_engine=engine, session_factory=test_session)
    second_load_summary = load_dev_synthetic_header_seed(target_engine=engine, session_factory=test_session)

    with test_session() as session:
        assert first_load_summary == second_load_summary
        assert len(session.scalars(select(CaseHeaderRecord)).all()) == 2
        assert len(session.scalars(select(ArtifactHeaderRecord)).all()) == 4
        assert len(session.scalars(select(ArtifactVersionRecord)).all()) == 4
        assert len(session.scalars(select(LumbarSpineMriIntakeRecord)).all()) == 1
        assert len(session.scalars(select(AuditEventRecord)).all()) == 4
