# Vibe Africa

**Africa Creates. The World Listens.**

Vibe Africa is an Africa-focused creator and culture platform spanning music, film, visual art and creator communities. It is being built under **E.A. Annor Ventures**, with **Anaase-Tech** as the technology identity.

This repository is the single engineering source of truth. GitHub currently reports its visibility as **public**, which conflicts with accepted ADR-0002's private-repository decision. No open-source licence is declared. Repository privacy is being handled separately by the owner; the project is not intended to be open source.

## Project status — 30 December 2026

- Repository: `Anaase-Tech/vibe-africa`; default branch: `main`.
- Latest `main` commit: `3a3ba8253e5a2d2b59a61ebcf12d8e23e54af26b` (documentation-only PR #10).
- Latest application-code commit currently on `main`: `2960a8d282a587deb8d1d489f06f05b1f4e4f591` (API liveness/readiness foundation and test isolation fix).
- PR #11 proposes the account/creator-workspace model and Firebase service boundaries. It remains open; its API CI and CodeQL runs were queued at the last status check. No passing result is claimed for those queued runs.
- A follow-on feature branch is implementing a narrow Firebase ID-token verification boundary. The route `GET /auth/providers/firebase/identity` is a provider-token diagnostic only; it does not create a Vibe Africa account, issue a platform session, link an account to PostgreSQL or authorize creator/audience actions.
- Firebase Admin Python SDK is an implementation candidate. No Firebase project, project ID, service identity, credentials, billing configuration or live signed-token test has been provisioned.
- The local API test harness for the Firebase candidate reported **19 passed, 1 skipped** using an isolated SDK test double. This validates the API boundary and error handling but is not a live Firebase integration or the actual GitHub Actions result.
- The existing PostgreSQL-backed API CI and CodeQL checks have passed on earlier verified commits. New PR checks remain subject to current GitHub Actions results.
- Branch protection on `main` remains disabled; required status checks are not enforced.
- Mobile application, web application, listener/creator registration, local account mapping, creator profiles, catalogue, licensed uploads, playback, subscriptions, creator payouts and production deployment are not yet implemented.
- Production readiness has not been achieved. No customer accounts, live catalogue, payments, licensed media, APK or production service is claimed to exist.

See `docs/operations/engineering-status.md` for exact commit and workflow evidence, `docs/product/capability-register.md` for implementation status, and `docs/operations/local-development.md` for the Firebase proof-of-concept boundary.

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
  src/vibe_api/          application, health checks and Firebase token boundary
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

## API foundation

The API exposes:

- `GET /health/live` — confirms that the process is responding. It does not claim that dependencies are healthy.
- `GET /health/ready` — performs a real database `SELECT 1` check. It returns HTTP 503 when the database is not configured or cannot be reached.
- `GET /auth/providers/firebase/identity` — candidate Firebase ID-token verification diagnostic. It returns verified provider identity claims only; platform account linking and authorization are explicitly not performed. Firebase authentication is disabled by default until a project and server credentials are configured.

Run the service from `services/api` after installing the package and setting `VIBE_DATABASE_URL`. See `docs/operations/local-development.md`.

## Current priorities

1. Complete review and verification of PR #11, then review the Firebase token-verification implementation PR.
2. Create and validate a dedicated Firebase development project and server identity before any live authentication test.
3. Implement local PostgreSQL account and authentication-identity mapping, then genuine registration, recovery and sign-in flows.
4. Build creator workspaces, server-side membership/permission checks and verified creator profiles.
5. Implement rights-aware catalogue ingestion and media processing before enabling uploads or playback.
6. Select payment and payout providers only after provider, settlement, compliance and reconciliation checks are complete.

See `docs/operations/engineering-status.md` for verified facts and `docs/product/capability-register.md` for the delivery map.
