# Local development — API foundation

## Prerequisites

- Python 3.13 or a supported Python version allowed by `services/api/pyproject.toml`.
- A PostgreSQL database for realistic integration work. SQLite is used only by the current isolated unit test for the generic SQLAlchemy connectivity check; it is not a production fallback.

## Install and test

From `services/api`:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test]'
python -m pytest -q
```

On Windows PowerShell, activate with `.venv\\Scripts\\Activate.ps1`.

## Run against a real database

Set `VIBE_DATABASE_URL` to a PostgreSQL SQLAlchemy URL using the `psycopg` driver. Keep the credential in a local environment variable or managed secret store; do not commit it. Then run:

```bash
uvicorn vibe_api.main:app --app-dir src --host 127.0.0.1 --port 8000
```

Check:

```bash
curl --fail http://127.0.0.1:8000/health/live
curl --fail http://127.0.0.1:8000/health/ready
```

The readiness endpoint returns 503 until it can successfully execute `SELECT 1` against the configured database. The live endpoint only confirms that the process responds.

## Current limitations

No user, creator, catalogue, payment, upload or playback endpoints have been implemented. Do not add a test-only or hard-coded credential to make the service appear ready.
