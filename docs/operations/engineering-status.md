# Engineering status — 30 December 2026

## Verified repository state

- GitHub repository: `Anaase-Tech/vibe-africa`; default branch: `main`.
- GitHub metadata reports visibility **Public**. This conflicts with accepted ADR-0002; the owner is handling privacy settings separately.
- Connected GitHub identity: `Berima1`; repository metadata returned admin, maintain and push permissions.
- Bootstrap commit: `eded9b84d7a3bffe0b07497ca91b2c6939e77719`.
- Latest `main` commit at this verification: `3a3ba8253e5a2d2b59a61ebcf12d8e23e54af26b`, a documentation-only squash merge of PR #10.
- Latest application-code commit currently on `main`: `2960a8d282a587deb8d1d489f06f05b1f4e4f591`, the API test-isolation fix in PR #8.
- PR #10 documentation correction was merged. Its pull-request API CI and CodeQL runs completed successfully before merge. The separate post-merge push runs `52820068423` (API CI) and `52820068403` (CodeQL) were still queued at the latest check.
- PR #11, `docs/identity-access-model-2026-12-30`, is open against `main`. Its latest head is `544113b5df7576e9c8b5d604d18094c22c024d8a`. API CI run `52821678957` and CodeQL run `52821678960` were queued at the latest check, not passed.
- PR #12, `feat/firebase-token-verification`, is open and stacked on PR #11. Its latest candidate head before this status-document correction is `55561b912bd42a7543d2e48a4f8100606f487a18`; it is not part of `main`.

## Current Firebase token-verification candidate

The candidate adds:

- Firebase Admin Python SDK dependency range `firebase-admin>=7.8,<7.9`.
- Explicit settings: `VIBE_FIREBASE_AUTH_ENABLED` (default false), `VIBE_FIREBASE_PROJECT_ID`, and `VIBE_FIREBASE_CHECK_REVOKED` (default true).
- Server-side Admin SDK verification using Application Default Credentials.
- Defensive checks for the expected issuer, audience, subject and UID consistency.
- HTTP 401 for missing/invalid/expired/revoked/disabled-user tokens and HTTP 503 when configuration or provider verification is unavailable.
- `GET /auth/providers/firebase/identity`, a diagnostic route that returns only minimal provider identity claims and explicitly reports `platform_authorization: not_performed`.
- Automated tests cover missing credentials, disabled configuration, invalid/expired/revoked/disabled-user tokens, invalid-argument/tenant-mismatch rejection, certificate-fetch/provider failures, issuer/audience/UID validation and revocation-check wiring.

**Not implemented by this candidate:** Firebase client SDK integration, user registration, password/Google sign-in UI, local PostgreSQL account mapping, account linking/recovery, first-party sessions, workspace authorization, App Check or any creator feature.

### Local verification limitation

An earlier isolated offline harness reported:

```text
19 passed, 1 skipped
```

That run preceded three later regression tests for revoked-token rejection, signing-certificate-fetch failure and tenant-mismatch classification. The final PR head has **not** had a fresh complete test run. The Firebase Admin SDK is represented by a local test double in the offline harness because this environment cannot reach package servers or a live Firebase project. This validates the FastAPI boundary and error-handling logic only; it does not prove Google's live token-signature verification, certificate retrieval, live revocation checks or project credentials.

### GitHub Actions runner queue observation

- PR #11 API CI run `52821678957` and CodeQL run `52821678960` were created at 19:17 UTC and remain queued with no job steps recorded.
- PR #12 has new API CI and CodeQL runs for its latest code/documentation candidate. Both are queued with no job steps recorded at the time of this update; the live PR description is the authoritative place for their current run IDs.
- The post-PR #10 `main` runs `52820068423` (API CI) and `52820068403` (CodeQL) were also still queued at the latest verification.
- GitHub Status records a runner-group-update incident on 30 December 2026 from 12:13 UTC, resolved at 16:21 UTC. The Vibe Africa runs above were created after that resolution; therefore this incident cannot be confirmed as the cause of the continuing queue. GitHub Status currently lists Actions as operational.
- Cause of the current queue delay is **unknown**. No job has been reported as failed; no job steps have executed. Do not treat queued checks as passes or failures. Recheck GitHub Actions before merge.

### Automated review status

- The Codex review bot did not complete its review of PR #11. Its attempt on commit `3f750460896d9cd5166c4346244c048b7829b66c` failed at 19:10:34 UTC; the bot then reported that its code-review usage limit had been reached.
- The Codex review bot did not complete its review of PR #12. Its attempt on the earlier commit `edf229bee21e20c61c09ae6d87485acd20b5f8bd` failed at 19:31:48 UTC, followed by the same usage-limit notice. That commit is not the current PR #12 head.
- These are review-tool failures, not successful reviews and not code findings. No successful Codex review is recorded for either current PR head. Do not treat the bot comments as approval.

No Firebase project, service account, workload identity, billing account, storage bucket or production environment has been configured. The project owner must create a separate development Firebase project before a live token test.

## Historical CI evidence

The following results remain verified for the corresponding historical commits:

- PR #8 candidate `cd33e3badf435d8f53516917955948d4073257c9`: API CI run `52527929654` passed (5 passed, 1 warning); CodeQL run `52527929611` passed.
- PR #8 merge commit `2960a8d282a587deb8d1d489f06f05b1f4e4f591`: API CI run `52528146814` passed; CodeQL run `52528146739` passed.
- Documentation-only PR #9 merge commit `b1320f9cb20b52c8bdfaa21ae3d59d037eb0a43b`: API CI run `52528907968` passed; CodeQL run `52528908092` passed.
- PR #10 pull-request API CI run `52529548195` and CodeQL run `52529548211` completed successfully before merge.

Earlier bootstrap runner-allocation failures and the successful runner diagnostic probe are retained in the repository's historical audit trail and prior status records. The original cause of the first runner-allocation failures remains unknown.

## Branch protection and repository privacy

Branch protection for `main` remains **disabled**. GitHub reports `protected: false`, no required status checks and no enforced review conversation resolution. The owner plans to handle repository privacy separately; no claim is made that the private setting has been applied.

## Not implemented / not production ready

- Android mobile application and responsive web application.
- Local listener/creator accounts, account linking and full authentication flows.
- Creator workspaces, memberships, permission storage and server-side creator authorization.
- Catalogue ingestion, rights review, media upload/processing, playback and CDN delivery.
- Subscriptions, payments, royalty accounting, creator payouts and reconciliation.
- Production PostgreSQL infrastructure, object storage, observability, backups and recovery.
- Production deployment and physical Samsung Galaxy A04e acceptance.

No real user accounts, licensed catalogue, working playback, payment processing, creator payout, installable APK or production service is claimed to exist.

## Immediate next steps

1. Obtain successful API CI and CodeQL results for PR #11; do not merge while their checks remain queued or missing.
2. Complete API CI and CodeQL for the Firebase token-verification feature PR.
3. Obtain a completed review of the current PR heads; the previous Codex review attempts were blocked by the review service's usage limit.
4. Provision a development Firebase project and managed server identity, then run a live signed-token proof of concept.
5. Add PostgreSQL migrations and local account/authentication-identity mapping after the identity model review.
6. Implement genuine registration, account recovery, creator workspaces and authorization in small reviewed PRs.
7. Continue to protect secrets, preserve exact evidence and keep all status claims aligned with tested commits.

## Engineering rule

Continue with audit → plan → implement → test → verify → review → merge. Do not mark a check as passed until its actual result is available.
