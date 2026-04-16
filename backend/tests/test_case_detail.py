from sqlalchemy.orm import sessionmaker

from app.application.case_detail import get_case_detail
from app.persistence.base import Base
from app.persistence.database import create_engine_from_url
from app.persistence.synthetic_seed import build_synthetic_header_seed


def test_case_detail_assembler_uses_synthetic_seed_records() -> None:
    database_url = "sqlite:///:memory:"
    engine = create_engine_from_url(database_url)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    synthetic_seed = build_synthetic_header_seed()

    Base.metadata.create_all(bind=engine)

    with test_session() as session:
        session.add_all(synthetic_seed.case_headers)
        session.commit()

        session.add_all(synthetic_seed.artifact_headers)
        session.commit()

        session.add_all(synthetic_seed.audit_events)
        session.commit()

    with test_session() as session:
        parent_detail = get_case_detail(session, "case-prior-auth-001")
        child_detail = get_case_detail(session, "case-appeal-001")
        missing_detail = get_case_detail(session, "case-missing-001")

        assert parent_detail is not None
        assert parent_detail.case_header.case_id == "case-prior-auth-001"
        assert parent_detail.parent_case_header is None
        assert [artifact.artifact_id for artifact in parent_detail.artifact_headers] == [
            "artifact-extracted-evidence-001",
            "artifact-fact-package-001",
        ]
        assert [event.audit_event_id for event in parent_detail.audit_events] == [
            "audit-case-created-001",
            "audit-artifact-linked-001",
        ]

        assert child_detail is not None
        assert child_detail.case_header.case_id == "case-appeal-001"
        assert child_detail.parent_case_header is not None
        assert child_detail.parent_case_header.case_id == "case-prior-auth-001"
        assert [artifact.artifact_id for artifact in child_detail.artifact_headers] == [
            "artifact-appeal-draft-001",
            "artifact-denial-classification-001",
        ]
        assert [event.audit_event_id for event in child_detail.audit_events] == [
            "audit-appeal-created-001",
            "audit-appeal-draft-linked-001",
        ]

        assert missing_detail is None
