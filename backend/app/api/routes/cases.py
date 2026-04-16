from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.application.case_detail import get_case_detail
from app.persistence.database import get_db_session
from app.persistence.queries import list_case_headers


router = APIRouter()


class CaseHeaderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    case_id: str
    parent_case_id: str | None
    case_type: str
    workflow_family: str
    case_state: str
    stop_state: str | None
    review_status: str


class ArtifactHeaderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    artifact_id: str
    artifact_version_id: str
    case_id: str
    artifact_family: str
    lifecycle_status: str
    review_status: str
    created_by: str
    version_number: int


class AuditEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    audit_event_id: str
    case_id: str
    artifact_id: str | None
    artifact_version_id: str | None
    event_type: str
    actor_type: str
    payload: dict[str, object] | None
    created_at: datetime


class LumbarSpineMriIntakePayloadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    case_id: str
    ordered_study_label: str
    indication_summary: str
    symptom_duration_summary: str
    prior_conservative_therapy_summary: str
    neurologic_deficit_present: bool
    red_flag_indicator_summary: str
    ordering_provider_specialty: str


class CaseDetailResponse(BaseModel):
    case_header: CaseHeaderResponse
    parent_case_header: CaseHeaderResponse | None
    intake_payload: LumbarSpineMriIntakePayloadResponse | None
    artifact_headers: list[ArtifactHeaderResponse]
    audit_events: list[AuditEventResponse]


@router.get("/cases", response_model=list[CaseHeaderResponse])
def get_cases(session: Session = Depends(get_db_session)) -> list[CaseHeaderResponse]:
    return [
        CaseHeaderResponse.model_validate(case_header, from_attributes=True)
        for case_header in list_case_headers(session)
    ]


@router.get("/cases/{case_id}", response_model=CaseDetailResponse)
def get_case(case_id: str, session: Session = Depends(get_db_session)) -> CaseDetailResponse:
    case_detail = get_case_detail(session, case_id)
    if case_detail is None:
        raise HTTPException(status_code=404, detail="Case not found")

    return CaseDetailResponse(
        case_header=CaseHeaderResponse.model_validate(
            case_detail.case_header,
            from_attributes=True,
        ),
        parent_case_header=(
            CaseHeaderResponse.model_validate(
                case_detail.parent_case_header,
                from_attributes=True,
            )
            if case_detail.parent_case_header is not None
            else None
        ),
        intake_payload=(
            LumbarSpineMriIntakePayloadResponse.model_validate(
                case_detail.intake_payload,
                from_attributes=True,
            )
            if case_detail.intake_payload is not None
            else None
        ),
        artifact_headers=[
            ArtifactHeaderResponse.model_validate(artifact_header, from_attributes=True)
            for artifact_header in case_detail.artifact_headers
        ],
        audit_events=[
            AuditEventResponse.model_validate(audit_event, from_attributes=True)
            for audit_event in case_detail.audit_events
        ],
    )
