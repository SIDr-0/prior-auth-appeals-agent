# Backend Guidance

`backend/` is the active implementation area for this phase.

## Scope Rules

- Keep backend changes small, typed, and reviewable.
- Preserve the Phase 1 scope: adult outpatient lumbar spine MRI only.
- Do not add frontend work, auth, external integrations, background jobs, or fake workflow logic.
- Do not implement domain rules, agent behavior, database schema, migrations, or a FastAPI app entrypoint in this step unless explicitly instructed.

## Required Future Separation

Preserve separate future concepts for:

- case workflow states
- artifact lifecycle states
- stop states
- review status
- workflow family
- artifact family

Do not collapse these into one generic `status` field or one overloaded control abstraction.

## Control Expectations

- Deterministic behavior, provenance, auditability, and escalation readiness must remain visible in backend design choices.
- Cases with missing support, conflicting evidence/policy, or low confidence must not be silently advanced.
- Prefer explicit structure over convenience shortcuts that make later review or traceability harder.
