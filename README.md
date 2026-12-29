# Vibe Africa

**Africa Creates. The World Listens.**

Vibe Africa is an Africa-focused creator and culture platform spanning music, film, visual art and creator communities. It is being built under **E.A. Annor Ventures**, with **Anaase-Tech** as the technology identity.

This repository is the single engineering source of truth. It is private by default. It is not an open-source release.

## Project status — 29 December 2026

- Legacy recovery and product scope: documented.
- Architecture baseline: documented; decisions that need supplier, legal or operational evidence remain explicitly open.
- Backend foundation: implemented — application liveness and database-backed readiness checks.
- Automated tests: local test suite executed; see `docs/operations/engineering-status.md`.
- Mobile application, web application, creator uploads, catalogue, playback, subscriptions, creator payouts and production deployment: **not yet implemented**.
- Production readiness: **not achieved**. No production service, customer data, payments or licensed catalogue is claimed to exist.

## Engineering principles

1. Real integrations only. No fake login, simulated payment, sample streaming, pretend upload, invented deployment URL or demo content presented as live functionality.
2. Audit → plan → implement → test → verify → review → merge. No merge on failed or missing required checks.
3. PR-first changes after repository bootstrap. Protect `main`; keep changes small and traceable.
4. Fail closed on authentication, authorization, rights, payment and configuration failures.
5. Never store secrets in Git. Production configuration must be supplied through managed secrets.
6. Preserve evidence. Report exact commit SHAs, commands, test results and limitations.
7. Design for low-cost Android devices and inconsistent connectivity, without making offline behaviour a promise until it is implemented and tested.
8. No production release until rights, privacy, security, payments, observability, backups and device acceptance gates have passed.

## Repository layout

```text
.github/workflows/       CI workflow
services/api/            FastAPI service foundation
  src/vibe_api/          application and readiness checks
  tests/                 automated tests
docs/
  product/               product brief, scope and capability register
  architecture/          system, data and integration boundaries
  decisions/             architecture decision records
  security/              threat model and security baseline
  operations/             environment, test and release guidance
  audits/                 legacy recovery and current engineering status
  brand/                  brand direction and design references
```

## First service: API health

The API exposes:

- `GET /health/live` — confirms that the process is responding. It does not claim that dependencies are healthy.
- `GET /health/ready` — performs a real database `SELECT 1` check. It returns HTTP 503 when the database is not configured or cannot be reached.

Run the service from `services/api` after installing the package and setting `VIBE_DATABASE_URL` to a real database connection string. See `docs/operations/local-development.md`.

## Current priorities

1. Push this verified foundation to the already-created private repository `Anaase-Tech/vibe-africa`.
2. Verify GitHub Actions on the first push, then configure branch protection and required checks before feature work.
3. Complete the detailed domain model, migrations, authentication and authorization design before implementing creator or listener accounts.
4. Build and verify a real Android-first client against real backend endpoints.
5. Implement rights-aware catalogue ingestion and media processing before enabling public uploads or playback.
6. Integrate a payment provider only after provider, settlement, compliance and reconciliation checks are complete.

See `docs/operations/engineering-status.md` for verified facts and `docs/product/capability-register.md` for the full delivery map.
