from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import create_app
from app.persistence.database import get_db_session
from app.persistence.dev_seed_loader import load_dev_synthetic_header_seed


@pytest.fixture
def seeded_case_client() -> Iterator[TestClient]:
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

    app = create_app()

    def override_get_db_session() -> Iterator[object]:
        session = test_session()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db_session] = override_get_db_session

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


def test_get_cases_returns_seeded_case_headers(seeded_case_client: TestClient) -> None:
    response = seeded_case_client.get("/cases")

    assert response.status_code == 200
    body = response.json()
    assert [case["case_id"] for case in body] == [
        "case-appeal-001",
        "case-prior-auth-001",
        "case-prior-auth-escalated-001",
        "case-prior-auth-ready-001",
    ]
    assert body[0]["workflow_family"] == "first_level_appeal_preparation"
    assert body[1]["stop_state"] == "blocked_non_terminal"


def test_get_parent_case_detail_returns_intake_and_latest_artifact_versions(
    seeded_case_client: TestClient,
) -> None:
    response = seeded_case_client.get("/cases/case-prior-auth-001")

    assert response.status_code == 200
    response_body = response.json()
    assert response_body["case_header"]["case_id"] == "case-prior-auth-001"
    assert response_body["parent_case_header"] is None
    assert response_body["intake_payload"] is not None
    assert [artifact["artifact_id"] for artifact in response_body["artifact_headers"]] == [
        "artifact-extracted-evidence-001",
        "artifact-fact-package-001",
    ]
    assert response_body["artifact_headers"][1]["artifact_version_id"] == "artifact-version-fact-package-001"
    assert [event["audit_event_id"] for event in response_body["audit_events"]] == [
        "audit-case-created-001",
        "audit-artifact-version-created-001",
    ]
    assert [document["source_document_id"] for document in response_body["source_documents"]] == [
        "source-document-prior-therapy-001",
        "source-document-prior-order-001",
    ]
    assert response_body["policy_snapshot"]["policy_snapshot_id"] == "policy-snapshot-prior-auth-001"
    assert [assessment["criterion_status"] for assessment in response_body["criterion_assessments"]] == [
        "satisfied",
        "satisfied",
        "missing_evidence",
    ]
    assert response_body["current_prior_auth_evaluation_outcome"] == "blocked_missing_evidence"
    assert response_body["current_readiness_summary"] is None
    assert response_body["current_missing_evidence_summary"] is None


def test_get_child_case_detail_returns_linked_parent_case_header(
    seeded_case_client: TestClient,
) -> None:
    response = seeded_case_client.get("/cases/case-appeal-001")

    assert response.status_code == 200
    response_body = response.json()
    assert response_body["case_header"]["case_id"] == "case-appeal-001"
    assert response_body["case_header"]["workflow_family"] == "first_level_appeal_preparation"
    assert response_body["parent_case_header"] is not None
    assert response_body["parent_case_header"]["case_id"] == "case-prior-auth-001"
    assert response_body["intake_payload"] is None
    assert [artifact["artifact_id"] for artifact in response_body["artifact_headers"]] == [
        "artifact-appeal-draft-001",
        "artifact-denial-classification-001",
    ]
    assert response_body["audit_events"][1]["artifact_version_id"] == "artifact-version-appeal-draft-001"
    assert response_body["source_documents"][0]["document_type"] == "denial_notice"
    assert response_body["policy_snapshot"]["policy_snapshot_id"] == "policy-snapshot-appeal-001"
    assert response_body["criterion_assessments"][2]["criterion_status"] == "unresolved"
    assert response_body["criterion_assessments"][2]["requires_escalation"] is True
    assert response_body["current_prior_auth_evaluation_outcome"] is None


def test_get_missing_case_detail_returns_404(seeded_case_client: TestClient) -> None:
    response = seeded_case_client.get("/cases/case-missing-001")

    assert response.status_code == 404
    assert response.json() == {"detail": "Case not found"}
