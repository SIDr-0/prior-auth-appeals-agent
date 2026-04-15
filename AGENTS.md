# Repository Guidance

This repository is for the portfolio project `Autonomous Prior Authorization and Appeals Agent`.

## Locked Constraints

- Use synthetic data only.
- Do not use or request real PHI.
- Do not implement real payer integrations.
- This system is for internal workflow preparation only and must never take payer-facing action.
- Backend-first only. Do not add frontend work unless explicitly instructed.
- Current implementation scope is Phase 1 for one case type only: adult outpatient lumbar spine MRI.
- The design must continue to preserve both workflow families:
  - pre-service prior authorization preparation
  - post-denial first-level appeal preparation

## Safety and Product Boundaries

- This is not a diagnostic system.
- This is not a treatment recommendation system.
- This is not a patient-facing chatbot.
- This is not a live payer submission system.
- Unsupported claims, missing evidence, conflicting policy/evidence, and low-confidence cases must not be silently advanced.
- Deterministic controls, auditability, provenance, and escalation are first-class requirements.

## Implementation Discipline

- Backend work should happen primarily under `backend/`.
- Preserve room for explicit case state, artifact lifecycle, stop-state semantics, review controls, and evidence traceability.
- Do not implement domain logic, agent logic, database models, Alembic migrations, or a FastAPI app entrypoint unless explicitly instructed.
- Do not create speculative modules just to “prepare” for future work.
- Do not expand scope without explicit instruction.

## Change Expectations

- Prefer small, typed, reviewable changes.
- Keep naming explicit and interview-defensible.
- When in doubt, preserve separation of concerns rather than collapsing future control concepts into generic shortcuts.
