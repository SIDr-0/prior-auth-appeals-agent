from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.persistence.models import ArtifactHeaderRecord, AuditEventRecord, CaseHeaderRecord
from app.persistence.queries import (
    get_case_header_by_id,
    list_artifact_headers_for_case,
    list_audit_events_for_case,
)


@dataclass(frozen=True)
class CaseDetail:
    """Read-only assembled case detail for internal backend use."""

    case_header: CaseHeaderRecord
    parent_case_header: CaseHeaderRecord | None
    artifact_headers: list[ArtifactHeaderRecord]
    audit_events: list[AuditEventRecord]


def get_case_detail(session: Session, case_id: str) -> CaseDetail | None:
    """Assemble one case detail view from existing read-only query helpers."""

    case_header = get_case_header_by_id(session, case_id)
    if case_header is None:
        return None

    parent_case_header = None
    if case_header.parent_case_id is not None:
        parent_case_header = get_case_header_by_id(session, case_header.parent_case_id)

    return CaseDetail(
        case_header=case_header,
        parent_case_header=parent_case_header,
        artifact_headers=list_artifact_headers_for_case(session, case_id),
        audit_events=list_audit_events_for_case(session, case_id),
    )
