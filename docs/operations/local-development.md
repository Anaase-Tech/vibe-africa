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

## Firebase identity-token verification proof of concept

The API includes a narrow diagnostic endpoint at `GET /auth/providers/firebase/identity`. It validates a Firebase client ID token using the Firebase Admin Python SDK and returns only the expected issuer, subject (Firebase UID) and email-verification boolean.

This endpoint **does not** create a Vibe Africa account, link a local account, issue a first-party session, check workspace membership, or authorize creator/audience operations. Do not use it as a substitute for the account and authorization work that follows.

To enable it in a local development environment, the owner must first create a dedicated Firebase development project and arrange server credentials outside the repository. Then configure:

```bash
export VIBE_FIREBASE_AUTH_ENABLED=true
export VIBE_FIREBASE_PROJECT_ID="<your-development-project-id>"
export VIBE_FIREBASE_CHECK_REVOKED=true
export GOOGLE_APPLICATION_CREDENTIALS="/secure/path/outside/the/repository/service-account.json"
```

The Admin SDK uses Application Default Credentials. On Google Cloud hosting, prefer the host's attached service identity/workload identity instead of distributing a service-account JSON file. Never commit the credential file, paste it into chat, include it in the mobile app, or print it in logs.

Request the endpoint with a Firebase ID token issued by the configured project:

```bash
curl --fail-with-body \
  -H "Authorization: Bearer <FIREBASE_ID_TOKEN>" \
  http://127.0.0.1:8000/auth/providers/firebase/identity
```

Expected boundary behaviour:

- Missing or invalid, expired, revoked, disabled-user, wrong-project or wrong-tenant token: HTTP 401.
- Firebase authentication not configured: HTTP 503.
- Firebase certificate/network/credential verification unavailable: HTTP 503; access is not granted.
- Valid Firebase token: HTTP 200 with minimal identity claims and `platform_authorization: not_performed`.

Revocation checking is enabled by default and can add an additional Firebase Auth backend request on every verified request. Any performance-driven change to this policy requires an explicit security review.

The automated API tests inject a test verifier to validate HTTP behaviour and use SDK monkeypatching to test claim checks. Those tests do **not** prove a real Firebase project, credential, signed ID token, Android client or live revocation check works. A live proof-of-concept run remains an acceptance gate.

## Current limitations

No listener registration or sign-in client flow, local account mapping, creator profile, catalogue, payment, upload or playback endpoints have been implemented. Do not add a test-only or hard-coded credential to make the service appear ready.
