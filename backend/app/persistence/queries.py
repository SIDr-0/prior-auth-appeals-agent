from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session, aliased

from app.persistence.models import (
    ArtifactHeaderRecord,
    ArtifactVersionRecord,
    AuditEventRecord,
    CaseHeaderRecord,
    LumbarSpineMriIntakeRecord,
)


@dataclass(frozen=True)
class ArtifactListItem:
    """Read-only artifact projection over the latest persisted artifact version."""

    artifact_id: str
    artifact_version_id: str
    case_id: str
    artifact_family: str
    lifecycle_status: str
    review_status: str
    created_by: str
    version_number: int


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


def list_artifact_headers_for_case(session: Session, case_id: str) -> list[ArtifactListItem]:
    """Return one latest-version artifact summary per case artifact in stable order."""

    latest_version = aliased(ArtifactVersionRecord)
    latest_version_number = (
        select(ArtifactVersionRecord.version_number)
        .where(ArtifactVersionRecord.artifact_id == ArtifactHeaderRecord.artifact_id)
        .order_by(ArtifactVersionRecord.version_number.desc())
        .limit(1)
        .scalar_subquery()
    )
    rows = session.execute(
        select(
            ArtifactHeaderRecord.artifact_id,
            latest_version.artifact_version_id,
            ArtifactHeaderRecord.case_id,
            ArtifactHeaderRecord.artifact_family,
            latest_version.lifecycle_status,
            latest_version.review_status,
            latest_version.created_by,
            latest_version.version_number,
        )
        .join(latest_version, latest_version.artifact_id == ArtifactHeaderRecord.artifact_id)
        .where(ArtifactHeaderRecord.case_id == case_id)
        .where(latest_version.version_number == latest_version_number)
        .order_by(ArtifactHeaderRecord.artifact_id.asc())
    ).all()
    return [ArtifactListItem(**row._mapping) for row in rows]


def list_audit_events_for_case(session: Session, case_id: str) -> list[AuditEventRecord]:
    """Return audit events for one case in ascending creation order."""

    return session.scalars(
        select(AuditEventRecord)
        .where(AuditEventRecord.case_id == case_id)
        .order_by(AuditEventRecord.created_at.asc(), AuditEventRecord.audit_event_id.asc())
    ).all()


def get_lumbar_spine_mri_intake_payload_for_case(
    session: Session,
    case_id: str,
) -> LumbarSpineMriIntakeRecord | None:
    """Return the linked lumbar spine MRI intake payload for one case, if present."""

    return session.scalar(
        select(LumbarSpineMriIntakeRecord).where(
            LumbarSpineMriIntakeRecord.case_id == case_id
        )
    )
