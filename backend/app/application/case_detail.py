from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.persistence.models import AuditEventRecord, CaseHeaderRecord, LumbarSpineMriIntakeRecord
from app.persistence.queries import (
    ArtifactListItem,
    CaseCriterionAssessmentListItem,
    EvidenceLedgerListItem,
    PolicySnapshotItem,
    SourceDocumentListItem,
    get_case_header_by_id,
    get_lumbar_spine_mri_intake_payload_for_case,
    get_policy_snapshot_for_case,
    list_artifact_headers_for_case,
    list_audit_events_for_case,
    list_case_criterion_assessments_for_case,
    list_evidence_ledger_entries_for_case,
    list_source_documents_for_case,
)


@dataclass(frozen=True)
class CaseDetail:
    """Read-only assembled case detail for internal backend use."""

    case_header: CaseHeaderRecord
    parent_case_header: CaseHeaderRecord | None
    intake_payload: LumbarSpineMriIntakeRecord | None
    artifact_headers: list[ArtifactListItem]
    audit_events: list[AuditEventRecord]
    source_documents: list[SourceDocumentListItem]
    policy_snapshot: PolicySnapshotItem | None
    evidence_ledger_entries: list[EvidenceLedgerListItem]
    criterion_assessments: list[CaseCriterionAssessmentListItem]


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
        intake_payload=get_lumbar_spine_mri_intake_payload_for_case(session, case_id),
        artifact_headers=list_artifact_headers_for_case(session, case_id),
        audit_events=list_audit_events_for_case(session, case_id),
        source_documents=list_source_documents_for_case(session, case_id),
        policy_snapshot=get_policy_snapshot_for_case(session, case_id),
        evidence_ledger_entries=list_evidence_ledger_entries_for_case(session, case_id),
        criterion_assessments=list_case_criterion_assessments_for_case(session, case_id),
    )
