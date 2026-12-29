# Vibe Africa

**Africa Creates. The World Listens.**

Vibe Africa is an Africa-focused creator and culture platform spanning music, film, visual art and creator communities. It is being built under **E.A. Annor Ventures**, with **Anaase-Tech** as the technology identity.

This repository is the single engineering source of truth. It is private by default. It is not an open-source release.

## Project status — 29 December 2026

- The private GitHub repository `Anaase-Tech/vibe-africa` is established. The first bootstrap commit is `eded9b84d7a3bffe0b07497ca91b2c6939e77719`.
- Product scope, architecture baseline, security threat inventory and delivery gates are documented. Decisions that require provider, legal or operational evidence remain open.
- Backend foundation implemented: API liveness and database-backed readiness checks.
- Local API tests: **4 passed, 1 skipped**. The skipped test requires a configured PostgreSQL URL; this local test run did not validate PostgreSQL integration.
- GitHub Actions: API CI and CodeQL workflows are active. Both their initial runs and one retry failed before any job step ran. CI is **not green** and the cause of the runner initialisation failure is not yet established.
- Main branch protection: **disabled** at the last GitHub inspection; pull-request and required-check enforcement still need to be configured.
- Mobile application, web application, listener/creator accounts, creator uploads, catalogue, playback, subscriptions, creator payouts and production deployment: **not yet implemented**.
- Production readiness: **not achieved**. No production service, customer data, payments or licensed catalogue is claimed to exist.

## Engineering principles

1. Real integrations only. No fake login, simulated payment, sample streaming, pretend upload, invented deployment URL or demo content presented as live functionality.
2. Audit → plan → implement → test → verify → review → merge. No merge on failed or missing required checks.
3. Pull-request-first changes after the repository bootstrap. Protect `main`; keep changes small and traceable.
4. Fail closed on authentication, authorization, rights, payment and configuration failures.
5. Never store secrets in Git. Production configuration must be supplied through managed secrets.
6. Preserve evidence. Report exact commit SHAs, commands, test results and limitations.
7. Design for low-cost Android devices and inconsistent connectivity, without making offline behaviour a promise until it is implemented and tested.
8. No production release until rights, privacy, security, payments, observability, backups and device acceptance gates have passed.

## Repository layout

```text
.github/workflows/       CI and CodeQL workflows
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

1. Resolve and verify GitHub Actions runner initialisation so jobs actually execute.
2. Obtain passing PostgreSQL-backed API CI and CodeQL results on the exact candidate commit.
3. Enable `main` branch protection and require pull requests plus the passing checks before feature merges.
4. Complete the detailed domain model, migrations, authentication and authorisation design before implementing creator or listener accounts.
5. Build and verify a real Android-first client against real backend endpoints.
6. Implement rights-aware catalogue ingestion and media processing before enabling public uploads or playback.
7. Integrate a payment provider only after provider, settlement, compliance and reconciliation checks are complete.

See `docs/operations/engineering-status.md` for verified facts and `docs/product/capability-register.md` for the delivery map.
