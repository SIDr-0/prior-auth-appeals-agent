from sqlalchemy.orm import sessionmaker

from app.application.case_detail import get_case_detail
from app.persistence.base import Base
from app.persistence.database import create_engine_from_url
from app.persistence.synthetic_seed import build_synthetic_header_seed


def test_case_detail_assembler_returns_seeded_control_backbone() -> None:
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
        session.add_all(synthetic_seed.source_documents)
        session.commit()
        session.add_all(synthetic_seed.policy_snapshots)
        session.commit()
        session.add_all(synthetic_seed.policy_criteria)
        session.commit()
        session.add_all(synthetic_seed.evidence_ledger_entries)
        session.commit()
        session.add_all(synthetic_seed.case_criterion_assessments)
        session.commit()
        session.add_all(synthetic_seed.criterion_assessment_evidence_links)
        session.commit()
        session.add_all(synthetic_seed.audit_events)
        session.commit()

    with test_session() as session:
        parent_detail = get_case_detail(session, "case-prior-auth-001")
        child_detail = get_case_detail(session, "case-appeal-001")
        missing_detail = get_case_detail(session, "case-missing-001")

        assert parent_detail is not None
        assert parent_detail.case_header.case_id == "case-prior-auth-001"
        assert parent_detail.case_header.stop_state.value == "blocked_non_terminal"
        assert parent_detail.parent_case_header is None
        assert parent_detail.intake_payload is not None
        assert [artifact.artifact_id for artifact in parent_detail.artifact_headers] == [
            "artifact-extracted-evidence-001",
            "artifact-fact-package-001",
        ]
        assert parent_detail.artifact_headers[1].artifact_version_id == "artifact-version-fact-package-001"
        assert [event.audit_event_id for event in parent_detail.audit_events] == ["audit-case-created-001", "audit-artifact-version-created-001"]
        assert len(parent_detail.source_documents) == 2
        assert parent_detail.policy_snapshot is not None
        assert len(parent_detail.policy_snapshot.criteria) == 3
        assert len(parent_detail.evidence_ledger_entries) == 2
        assert parent_detail.criterion_assessments[2].criterion_status == "missing_evidence"
        assert parent_detail.current_prior_auth_evaluation_outcome == "blocked_missing_evidence"
        assert parent_detail.current_missing_evidence_summary is None

        ready_detail = get_case_detail(session, "case-prior-auth-ready-001")
        assert ready_detail is not None
        assert ready_detail.case_header.workflow_family.value == "prior_auth_preparation"
        assert len(ready_detail.criterion_assessments) == 3
        assert ready_detail.current_prior_auth_evaluation_outcome is None

        assert child_detail is not None
        assert child_detail.parent_case_header is not None
        assert child_detail.parent_case_header.case_id == "case-prior-auth-001"
        assert child_detail.intake_payload is None
        assert [artifact.artifact_id for artifact in child_detail.artifact_headers] == [
            "artifact-appeal-draft-001",
            "artifact-denial-classification-001",
        ]
        assert child_detail.audit_events[1].artifact_version_id == "artifact-version-appeal-draft-001"
        assert child_detail.source_documents[0].source_document_id == "source-document-appeal-denial-001"
        assert child_detail.policy_snapshot is not None
        assert child_detail.criterion_assessments[2].requires_escalation is True
        assert child_detail.current_prior_auth_evaluation_outcome is None

        assert missing_detail is None
