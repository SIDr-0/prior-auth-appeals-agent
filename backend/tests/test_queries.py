from sqlalchemy.orm import sessionmaker

from app.persistence.base import Base
from app.persistence.database import create_engine_from_url
from app.persistence.queries import (
    get_policy_snapshot_for_case,
    get_case_header_by_id,
    list_case_criterion_assessments_for_case,
    list_artifact_headers_for_case,
    list_audit_events_for_case,
    list_case_headers,
    list_evidence_ledger_entries_for_case,
    list_source_documents_for_case,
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
        case_headers = list_case_headers(session)
        parent_case = get_case_header_by_id(session, "case-prior-auth-001")
        child_case = get_case_header_by_id(session, "case-appeal-001")
        parent_artifacts = list_artifact_headers_for_case(session, "case-prior-auth-001")
        child_artifacts = list_artifact_headers_for_case(session, "case-appeal-001")
        parent_audits = list_audit_events_for_case(session, "case-prior-auth-001")
        ready_case = get_case_header_by_id(session, "case-prior-auth-ready-001")
        child_audits = list_audit_events_for_case(session, "case-appeal-001")
        parent_documents = list_source_documents_for_case(session, "case-prior-auth-001")
        child_policy = get_policy_snapshot_for_case(session, "case-appeal-001")
        parent_evidence = list_evidence_ledger_entries_for_case(session, "case-prior-auth-001")
        child_assessments = list_case_criterion_assessments_for_case(session, "case-appeal-001")

        assert [case.case_id for case in case_headers] == [
            "case-appeal-001",
            "case-prior-auth-001",
            "case-prior-auth-escalated-001",
            "case-prior-auth-ready-001",
        ]
        assert parent_case is not None
        assert parent_case.parent_case_id is None
        assert parent_case.stop_state.value == "blocked_non_terminal"
        assert ready_case is not None
        assert ready_case.workflow_family.value == "prior_auth_preparation"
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
        assert [event.audit_event_id for event in parent_audits] == ["audit-case-created-001", "audit-artifact-version-created-001"]
        assert child_audits[1].artifact_version_id == "artifact-version-appeal-draft-001"
        assert parent_documents[0].source_document_id == "source-document-prior-therapy-001"
        assert child_policy is not None
        assert [criterion.criterion_key for criterion in child_policy.criteria] == [
            "denial_basis_addressed",
            "clinical_need_restated",
            "remaining_gap_resolution",
        ]
        assert {entry.evidence_ledger_entry_id for entry in parent_evidence} == {
            "evidence-prior-duration-001",
            "evidence-prior-therapy-001",
        }
        assert child_assessments[2].evidence_ledger_entry_ids == ["evidence-appeal-denial-001"]
