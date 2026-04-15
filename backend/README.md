# Backend Scaffold

This directory contains the minimal runnable backend-first shell for the project.

At this stage:

- `app/main.py` defines the FastAPI application entrypoint.
- `GET /health` is the only API route.
- `app/config.py` contains a minimal settings stub used at startup.
- `tests/` covers importability and the health endpoint only.
- No domain logic, workflow logic, database wiring, schema definitions, or migrations are included.

The current scaffold is intentionally small so future work can add explicit control surfaces without unwinding premature structure.
