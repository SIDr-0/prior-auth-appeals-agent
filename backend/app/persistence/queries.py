from sqlalchemy import select
from sqlalchemy.orm import Session

from app.persistence.models import ArtifactHeaderRecord, AuditEventRecord, CaseHeaderRecord


def list_case_headers(session: Session) -> list[CaseHeaderRecord]:
    """Return all persisted case headers in stable case_id order."""

    return session.scalars(
        select(CaseHeaderRecord).order_by(CaseHeaderRecord.case_id.asc())
    ).all()


def get_case_header_by_id(session: Session, case_id: str) -> CaseHeaderRecord | None:
    """Return one persisted case header by case_id, if present."""

    return session.scalar(
        select(CaseHeaderRecord).where(CaseHeaderRecord.case_id == case_id)
    )


def list_artifact_headers_for_case(session: Session, case_id: str) -> list[ArtifactHeaderRecord]:
    """Return artifact headers linked to one case in stable artifact_id order."""

    return session.scalars(
        select(ArtifactHeaderRecord)
        .where(ArtifactHeaderRecord.case_id == case_id)
        .order_by(ArtifactHeaderRecord.artifact_id.asc())
    ).all()


def list_audit_events_for_case(session: Session, case_id: str) -> list[AuditEventRecord]:
    """Return audit events for one case in ascending creation order."""

    return session.scalars(
        select(AuditEventRecord)
        .where(AuditEventRecord.case_id == case_id)
        .order_by(AuditEventRecord.created_at.asc(), AuditEventRecord.audit_event_id.asc())
    ).all()
