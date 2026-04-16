from dataclasses import dataclass

from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.persistence.base import Base
from app.persistence.database import SessionLocal, engine
from app.persistence.synthetic_seed import build_synthetic_header_seed


@dataclass(frozen=True)
class DevSeedLoadSummary:
    """Simple summary for local synthetic seed bootstrap runs."""

    case_header_count: int
    artifact_header_count: int
    audit_event_count: int


def load_dev_synthetic_header_seed(
    target_engine: Engine | None = None,
    session_factory: sessionmaker[Session] | None = None,
) -> DevSeedLoadSummary:
    """Reset the local schema and load the synthetic header seed for demo use."""

    resolved_engine = target_engine or engine
    resolved_session_factory = session_factory or SessionLocal
    synthetic_seed = build_synthetic_header_seed()

    Base.metadata.drop_all(bind=resolved_engine)
    Base.metadata.create_all(bind=resolved_engine)

    with resolved_session_factory() as session:
        session.add_all(synthetic_seed.case_headers)
        session.commit()

        session.add_all(synthetic_seed.artifact_headers)
        session.commit()

        session.add_all(synthetic_seed.audit_events)
        session.commit()

    return DevSeedLoadSummary(
        case_header_count=len(synthetic_seed.case_headers),
        artifact_header_count=len(synthetic_seed.artifact_headers),
        audit_event_count=len(synthetic_seed.audit_events),
    )
