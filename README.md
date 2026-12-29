# Vibe Africa

**Africa Creates. The World Listens.**

Vibe Africa is an Africa-focused creator and culture platform spanning music, film, visual art and creator communities. It is being built under **E.A. Annor Ventures**, with **Anaase-Tech** as the technology identity.

This repository is the single engineering source of truth. GitHub currently reports its visibility as **public**, which conflicts with accepted ADR-0002's private-repository decision. No open-source licence is declared. Restore private visibility before treating this as a private development workspace.

## Project status — 29 December 2026

- GitHub repository: `Anaase-Tech/vibe-africa`; the initial bootstrap commit was `eded9b84d7a3bffe0b07497ca91b2c6939e77719`.
- Latest application-code commit before documentation reconciliation: `2960a8d282a587deb8d1d489f06f05b1f4e4f591` (`test: isolate database-unconfigured cases from CI env`).
- Documentation-only PR #9 merged as `b1320f9cb20b52c8bdfaa21ae3d59d037eb0a43b`; its post-merge API CI and CodeQL checks both passed.
- Product scope, architecture baseline, security threat inventory and delivery gates are documented. Decisions requiring provider, legal or operational evidence remain open.
- Backend foundation implemented: API liveness and database-backed readiness checks.
- Local API tests: **4 passed, 1 skipped**. The skipped case requires a configured PostgreSQL URL; the local test run did not validate PostgreSQL integration.
- PostgreSQL-backed API CI: **passed** on PR #8 (5 tests passed), on the PR #8 merge commit, and on the documentation-only PR #9 merge commit.
- CodeQL: passed on PR #8, on the PR #8 merge commit, and on the documentation-only PR #9 merge commit.
- A temporary runner probe passed on both push and pull-request events. The first bootstrap workflow attempts had failed before runner allocation; the exact cause of those early failures remains unknown.
- Branch protection on `main`: **disabled**; no required status checks are enforced.
- Repository visibility: **public at the last GitHub metadata check**, contrary to the private-only ADR-0002 decision.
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

1. Restore private repository visibility in accordance with ADR-0002.
2. Enable branch protection for `main`, require pull requests and make the passing API CI and CodeQL checks mandatory.
3. Complete the detailed domain model, migrations, authentication and authorization design before implementing creator or listener accounts.
4. Build and verify a real Android-first client against real backend endpoints.
5. Implement rights-aware catalogue ingestion and media processing before enabling public uploads or playback.
6. Integrate a payment provider only after provider, settlement, compliance and reconciliation checks are complete.

See `docs/operations/engineering-status.md` for verified facts and `docs/product/capability-register.md` for the delivery map.
