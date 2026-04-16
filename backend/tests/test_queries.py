from sqlalchemy.orm import sessionmaker

from app.persistence.base import Base
from app.persistence.database import create_engine_from_url
from app.persistence.queries import (
    get_case_header_by_id,
    list_artifact_headers_for_case,
    list_audit_events_for_case,
    list_case_headers,
)
from app.persistence.synthetic_seed import build_synthetic_header_seed


def test_read_only_queries_work_against_synthetic_seed() -> None:
    engine = create_engine_from_url("sqlite:///:memory:")
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    synthetic_seed = build_synthetic_header_seed()

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add_all(synthetic_seed.case_headers)
        session.commit()
        session.add_all(synthetic_seed.artifact_headers)
        session.commit()
        session.add_all(synthetic_seed.artifact_versions)
        session.commit()
        session.add_all(synthetic_seed.intake_payloads)
        session.commit()
        session.add_all(synthetic_seed.audit_events)
        session.commit()

    with test_session() as session:
        case_headers = list_case_headers(session)
        parent_case = get_case_header_by_id(session, "case-prior-auth-001")
        child_case = get_case_header_by_id(session, "case-appeal-001")
        parent_artifacts = list_artifact_headers_for_case(session, "case-prior-auth-001")
        child_artifacts = list_artifact_headers_for_case(session, "case-appeal-001")
        parent_audits = list_audit_events_for_case(session, "case-prior-auth-001")
        child_audits = list_audit_events_for_case(session, "case-appeal-001")

        assert [case.case_id for case in case_headers] == ["case-appeal-001", "case-prior-auth-001"]
        assert parent_case is not None
        assert parent_case.parent_case_id is None
        assert child_case is not None
        assert child_case.parent_case_id == "case-prior-auth-001"
        assert [artifact.artifact_id for artifact in parent_artifacts] == [
            "artifact-extracted-evidence-001",
            "artifact-fact-package-001",
        ]
        assert parent_artifacts[1].artifact_version_id == "artifact-version-fact-package-001"
        assert [artifact.artifact_id for artifact in child_artifacts] == [
            "artifact-appeal-draft-001",
            "artifact-denial-classification-001",
        ]
        assert [event.audit_event_id for event in parent_audits] == [
            "audit-case-created-001",
            "audit-artifact-version-created-001",
        ]
        assert child_audits[1].artifact_version_id == "artifact-version-appeal-draft-001"
