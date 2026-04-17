from dataclasses import dataclass
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session, aliased

from app.persistence.models import (
    ArtifactHeaderRecord,
    ArtifactVersionRecord,
    AuditEventRecord,
    CaseHeaderRecord,
    CaseCriterionAssessmentRecord,
    CriterionAssessmentEvidenceLinkRecord,
    EvidenceLedgerEntryRecord,
    LumbarSpineMriIntakeRecord,
    PolicyCriterionRecord,
    PolicySnapshotRecord,
    PriorAuthMissingEvidenceSummaryItemRecord,
    PriorAuthMissingEvidenceSummaryRecord,
    PriorAuthReadinessSummaryItemRecord,
    PriorAuthReadinessSummaryRecord,
    SourceDocumentRecord,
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


@dataclass(frozen=True)
class SourceDocumentListItem:
    """Bounded source document summary for read-only case detail views."""

    source_document_id: str
    case_id: str
    document_type: str
    title: str
    document_date: date | None
    content_summary: str


@dataclass(frozen=True)
class PolicyCriterionListItem:
    """Ordered policy criterion summary."""

    policy_criterion_id: str
    criterion_order: int
    criterion_key: str
    description: str


@dataclass(frozen=True)
class PolicySnapshotItem:
    """Case-bound policy snapshot with ordered criteria."""

    policy_snapshot_id: str
    case_id: str
    policy_identifier: str
    title: str
    policy_version: str | None
    effective_date: date | None
    criteria: list[PolicyCriterionListItem]


@dataclass(frozen=True)
class EvidenceLedgerListItem:
    """Read-only evidence ledger summary with explicit source provenance."""

    evidence_ledger_entry_id: str
    case_id: str
    source_document_id: str
    evidence_type: str
    fact_text: str
    provenance_locator: str
    is_verified: bool


@dataclass(frozen=True)
class CaseCriterionAssessmentListItem:
    """Criterion assessment summary with linked evidence ids."""

    case_criterion_assessment_id: str
    case_id: str
    policy_criterion_id: str
    criterion_status: str
    rationale_summary: str
    requires_escalation: bool
    evidence_ledger_entry_ids: list[str]


@dataclass(frozen=True)
class PriorAuthReadinessSummaryItem:
    """Typed readiness criterion line item for current canonical case reads."""

    policy_criterion_id: str
    criterion_key: str
    criterion_status: str
    rationale_summary: str
    evidence_count: int


@dataclass(frozen=True)
class PriorAuthReadinessSummaryItemView:
    """Typed readiness summary payload exposed by current canonical reads."""

    artifact_id: str
    artifact_version_id: str
    case_id: str
    policy_snapshot_id: str
    outcome: str
    applicable_criteria_count: int
    satisfied_criteria_count: int
    not_applicable_criteria_count: int
    criteria: list[PriorAuthReadinessSummaryItem]


@dataclass(frozen=True)
class PriorAuthMissingEvidenceSummaryItem:
    """Typed blocked criterion line item for current canonical case reads."""

    policy_criterion_id: str
    criterion_key: str
    criterion_status: str
    rationale_summary: str
    requires_escalation: bool
    evidence_count: int


@dataclass(frozen=True)
class PriorAuthMissingEvidenceSummaryItemView:
    """Typed missing-evidence summary payload exposed by current canonical reads."""

    artifact_id: str
    artifact_version_id: str
    case_id: str
    policy_snapshot_id: str
    outcome: str
    blocking_criteria_count: int
    applicable_criteria_count: int
    criteria: list[PriorAuthMissingEvidenceSummaryItem]


def _source_document_content_summary(source_document: SourceDocumentRecord) -> str:
    if source_document.content_payload:
        summary = source_document.content_payload.get("summary")
        if isinstance(summary, str):
            return summary
    if source_document.body_text:
        return source_document.body_text[:200]
    return source_document.title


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


def list_source_documents_for_case(session: Session, case_id: str) -> list[SourceDocumentListItem]:
    """Return bounded source document summaries in stable document-date order."""

    documents = session.scalars(
        select(SourceDocumentRecord)
        .where(SourceDocumentRecord.case_id == case_id)
        .order_by(SourceDocumentRecord.document_date.asc(), SourceDocumentRecord.source_document_id.asc())
    ).all()
    return [
        SourceDocumentListItem(
            source_document_id=document.source_document_id,
            case_id=document.case_id,
            document_type=document.document_type,
            title=document.title,
            document_date=document.document_date,
            content_summary=_source_document_content_summary(document),
        )
        for document in documents
    ]


def get_policy_snapshot_for_case(session: Session, case_id: str) -> PolicySnapshotItem | None:
    """Return one case-bound policy snapshot with ordered criteria, if present."""

    snapshot = session.scalar(
        select(PolicySnapshotRecord).where(PolicySnapshotRecord.case_id == case_id)
    )
    if snapshot is None:
        return None

    criteria = session.scalars(
        select(PolicyCriterionRecord)
        .where(PolicyCriterionRecord.policy_snapshot_id == snapshot.policy_snapshot_id)
        .order_by(PolicyCriterionRecord.criterion_order.asc(), PolicyCriterionRecord.policy_criterion_id.asc())
    ).all()

    return PolicySnapshotItem(
        policy_snapshot_id=snapshot.policy_snapshot_id,
        case_id=snapshot.case_id,
        policy_identifier=snapshot.policy_identifier,
        title=snapshot.title,
        policy_version=snapshot.policy_version,
        effective_date=snapshot.effective_date,
        criteria=[
            PolicyCriterionListItem(
                policy_criterion_id=criterion.policy_criterion_id,
                criterion_order=criterion.criterion_order,
                criterion_key=criterion.criterion_key,
                description=criterion.description,
            )
            for criterion in criteria
        ],
    )


def list_evidence_ledger_entries_for_case(
    session: Session,
    case_id: str,
) -> list[EvidenceLedgerListItem]:
    """Return evidence ledger entries in stable order for one case."""

    rows = session.scalars(
        select(EvidenceLedgerEntryRecord)
        .where(EvidenceLedgerEntryRecord.case_id == case_id)
        .order_by(
            EvidenceLedgerEntryRecord.source_document_id.asc(),
            EvidenceLedgerEntryRecord.evidence_ledger_entry_id.asc(),
        )
    ).all()
    return [
        EvidenceLedgerListItem(
            evidence_ledger_entry_id=row.evidence_ledger_entry_id,
            case_id=row.case_id,
            source_document_id=row.source_document_id,
            evidence_type=row.evidence_type,
            fact_text=row.fact_text,
            provenance_locator=row.provenance_locator,
            is_verified=row.is_verified,
        )
        for row in rows
    ]


def list_case_criterion_assessments_for_case(
    session: Session,
    case_id: str,
) -> list[CaseCriterionAssessmentListItem]:
    """Return criterion assessments with linked evidence ids in criterion order."""

    assessment_rows = session.execute(
        select(
            CaseCriterionAssessmentRecord.case_criterion_assessment_id,
            CaseCriterionAssessmentRecord.case_id,
            CaseCriterionAssessmentRecord.policy_criterion_id,
            CaseCriterionAssessmentRecord.criterion_status,
            CaseCriterionAssessmentRecord.rationale_summary,
            CaseCriterionAssessmentRecord.requires_escalation,
            PolicyCriterionRecord.criterion_order,
        )
        .join(
            PolicyCriterionRecord,
            PolicyCriterionRecord.policy_criterion_id == CaseCriterionAssessmentRecord.policy_criterion_id,
        )
        .where(CaseCriterionAssessmentRecord.case_id == case_id)
        .order_by(PolicyCriterionRecord.criterion_order.asc(), CaseCriterionAssessmentRecord.case_criterion_assessment_id.asc())
    ).all()
    links = session.execute(
        select(
            CriterionAssessmentEvidenceLinkRecord.case_criterion_assessment_id,
            CriterionAssessmentEvidenceLinkRecord.evidence_ledger_entry_id,
        )
        .join(
            CaseCriterionAssessmentRecord,
            CaseCriterionAssessmentRecord.case_criterion_assessment_id
            == CriterionAssessmentEvidenceLinkRecord.case_criterion_assessment_id,
        )
        .where(CaseCriterionAssessmentRecord.case_id == case_id)
        .order_by(CriterionAssessmentEvidenceLinkRecord.evidence_ledger_entry_id.asc())
    ).all()
    evidence_ids_by_assessment: dict[str, list[str]] = {}
    for link in links:
        evidence_ids_by_assessment.setdefault(link.case_criterion_assessment_id, []).append(
            link.evidence_ledger_entry_id
        )

    return [
        CaseCriterionAssessmentListItem(
            case_criterion_assessment_id=row.case_criterion_assessment_id,
            case_id=row.case_id,
            policy_criterion_id=row.policy_criterion_id,
            criterion_status=row.criterion_status,
            rationale_summary=row.rationale_summary,
            requires_escalation=row.requires_escalation,
            evidence_ledger_entry_ids=evidence_ids_by_assessment.get(
                row.case_criterion_assessment_id,
                [],
            ),
        )
        for row in assessment_rows
    ]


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


def _get_current_canonical_artifact_version(
    session: Session,
    case_id: str,
    artifact_family: str,
) -> tuple[str, str] | None:
    row = session.execute(
        select(
            ArtifactHeaderRecord.artifact_id,
            ArtifactVersionRecord.artifact_version_id,
        )
        .join(
            ArtifactVersionRecord,
            ArtifactVersionRecord.artifact_id == ArtifactHeaderRecord.artifact_id,
        )
        .where(ArtifactHeaderRecord.case_id == case_id)
        .where(ArtifactHeaderRecord.artifact_family == artifact_family)
        .where(ArtifactVersionRecord.lifecycle_status == "canonical")
        .order_by(ArtifactVersionRecord.version_number.desc())
        .limit(1)
    ).one_or_none()
    if row is None:
        return None
    return row.artifact_id, row.artifact_version_id


def get_current_canonical_prior_auth_readiness_summary(
    session: Session,
    case_id: str,
) -> PriorAuthReadinessSummaryItemView | None:
    """Return the current canonical typed readiness summary for one case, if present."""

    artifact_ref = _get_current_canonical_artifact_version(
        session,
        case_id,
        "readiness_summary",
    )
    if artifact_ref is None:
        return None

    artifact_id, artifact_version_id = artifact_ref
    summary = session.scalar(
        select(PriorAuthReadinessSummaryRecord).where(
            PriorAuthReadinessSummaryRecord.artifact_version_id == artifact_version_id
        )
    )
    if summary is None:
        return None

    items = session.scalars(
        select(PriorAuthReadinessSummaryItemRecord)
        .where(PriorAuthReadinessSummaryItemRecord.artifact_version_id == artifact_version_id)
        .order_by(PriorAuthReadinessSummaryItemRecord.policy_criterion_id.asc())
    ).all()
    return PriorAuthReadinessSummaryItemView(
        artifact_id=artifact_id,
        artifact_version_id=artifact_version_id,
        case_id=summary.case_id,
        policy_snapshot_id=summary.policy_snapshot_id,
        outcome=summary.outcome,
        applicable_criteria_count=summary.applicable_criteria_count,
        satisfied_criteria_count=summary.satisfied_criteria_count,
        not_applicable_criteria_count=summary.not_applicable_criteria_count,
        criteria=[
            PriorAuthReadinessSummaryItem(
                policy_criterion_id=item.policy_criterion_id,
                criterion_key=item.criterion_key,
                criterion_status=item.criterion_status,
                rationale_summary=item.rationale_summary,
                evidence_count=item.evidence_count,
            )
            for item in items
        ],
    )


def get_current_canonical_prior_auth_missing_evidence_summary(
    session: Session,
    case_id: str,
) -> PriorAuthMissingEvidenceSummaryItemView | None:
    """Return the current canonical typed missing-evidence summary for one case, if present."""

    artifact_ref = _get_current_canonical_artifact_version(
        session,
        case_id,
        "missing_evidence_summary",
    )
    if artifact_ref is None:
        return None

    artifact_id, artifact_version_id = artifact_ref
    summary = session.scalar(
        select(PriorAuthMissingEvidenceSummaryRecord).where(
            PriorAuthMissingEvidenceSummaryRecord.artifact_version_id == artifact_version_id
        )
    )
    if summary is None:
        return None

    items = session.scalars(
        select(PriorAuthMissingEvidenceSummaryItemRecord)
        .where(PriorAuthMissingEvidenceSummaryItemRecord.artifact_version_id == artifact_version_id)
        .order_by(PriorAuthMissingEvidenceSummaryItemRecord.policy_criterion_id.asc())
    ).all()
    return PriorAuthMissingEvidenceSummaryItemView(
        artifact_id=artifact_id,
        artifact_version_id=artifact_version_id,
        case_id=summary.case_id,
        policy_snapshot_id=summary.policy_snapshot_id,
        outcome=summary.outcome,
        blocking_criteria_count=summary.blocking_criteria_count,
        applicable_criteria_count=summary.applicable_criteria_count,
        criteria=[
            PriorAuthMissingEvidenceSummaryItem(
                policy_criterion_id=item.policy_criterion_id,
                criterion_key=item.criterion_key,
                criterion_status=item.criterion_status,
                rationale_summary=item.rationale_summary,
                requires_escalation=item.requires_escalation,
                evidence_count=item.evidence_count,
            )
            for item in items
        ],
    )
