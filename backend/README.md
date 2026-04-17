# Backend Scaffold

This directory contains the minimal runnable backend-first shell for the project.

At this stage:

- `app/main.py` defines the FastAPI application entrypoint.
- `GET /health`, `GET /cases`, and `GET /cases/{case_id}` are available read-only routes.
- `app/config.py` contains a minimal settings stub used at startup.
- `app/persistence/dev_seed_loader.py` and `app/dev/load_synthetic_seed.py` provide a dev-only synthetic seed path for the local SQLite database.
- `alembic.ini` and `alembic/` provide the migration path for the control backbone and truth-layer schema.
- `tests/` covers the current contracts, persistence layer, query helpers, case-detail assembly, and read-only API surface.
- No workflow logic, agent behavior, or payer integrations are included.

The current scaffold is intentionally small so future work can add explicit control surfaces without unwinding premature structure.

## Local Dev

Install dependencies from `backend/`:

```powershell
python -m pip install -e .[dev]
```

Load the local synthetic header seed into the configured SQLite database:

```powershell
python -m app.dev.load_synthetic_seed
```

Apply the initial schema migration from `backend/`:

```powershell
python -m alembic upgrade head
```

Start the FastAPI app locally from `backend/`:

```powershell
python -m uvicorn app.main:app --reload
```
