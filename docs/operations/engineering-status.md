# Engineering status — 31 December 2026

## Verified repository state

- Repository: Anaase-Tech/vibe-africa; default branch: main.
- Main commit at this baseline: 3a3ba8253e5a2d2b59a61ebcf12d8e23e54af26b.
- Last verified application-code commit on main: 2960a8d282a587deb8d1d489f06f05b1f4e4f591.
- GitHub metadata reports repository visibility Public. The owner is handling privacy settings separately; no claim is made that the private setting has been applied.
- Branch protection for main was reported disabled. The rulesets endpoint returned an empty list. No mandatory status checks are configured at this baseline.

## Open engineering changes

| PR | Scope | State | Verified status |
|---|---|---|---|
| #11 | Identity and creator-workspace model | Open | API CI run 52821678957 and CodeQL run 52821678960 completed successfully on the PR head. |
| #12 | Firebase ID-token verification | Open, stacked on #11 | Head bbf89613291a9a562798e831cb23689f762ee576; API CI run 52829527425 and CodeQL run 52829527339 completed successfully. |
| #13 | PostgreSQL identity/workspace schema proposal | Draft, stacked on #11 | Documentation only; API CI run 52829052329 and CodeQL run 52829052331 completed successfully. |
| #14 | CI hardening | Draft | Head `be9a85b772ee83c8d51fdbe82d801399e3b86d76`; API CI `52996356866` and CodeQL `52996356709` both completed successfully on this exact head. Required CI Gate, Gitleaks and Trivy all passed; main branch protection remains an owner action. |

PRs #11, #12 and #13 now have successful API CI and CodeQL checks on their recorded heads. PR #14's first hardening run started successfully; its concrete findings are recorded below. The earlier runner-queue delays are not a blocker for this run.

## Current implementation truth

- FastAPI liveness and PostgreSQL-backed readiness checks are implemented.
- The Firebase verification route is a candidate backend-only proof of concept on PR #12. Firebase auth remains disabled by default. The final candidate has not completed a full CI run or live Firebase project validation.
- PR #12 added a regression case for Firebase tenant-mismatch classification; the current branch uses the Firebase Admin SDK InvalidArgumentError family for credential rejection, while certificate-fetch/provider errors remain unavailable responses.
- PR #13 proposes the identity schema but creates no SQLAlchemy models, Alembic revision or database object.
- No Android client, web client, local account mapping, creator workspace runtime, catalogue, upload, playback, subscription, payout, or production deployment is complete.
- No Firebase project, service identity, credentials, billing account, storage bucket or production hosting target is configured.

## CI hardening and CD

The current mainline workflow baseline runs PostgreSQL API tests and Python CodeQL. The hardening branch proposes:

- One aggregate required CI gate covering PostgreSQL tests, Ruff, Bandit, pip-audit, Gitleaks, Docker build and Trivy image scan. The optional Dependency Review action returned HTTP 403 and is removed from the required workflow pending investigation.
- CodeQL for Python and GitHub Actions workflow code using the extended security queries.
- Full commit-SHA pins for GitHub Actions, read-only job permissions, disabled checkout credential persistence, per-PR concurrency and timeouts.
- Dependabot coverage for Python dependencies, Docker base images and GitHub Actions.
- A staged CD strategy. Production CD remains deferred until a hosting target, database, staging/prod environments, identity, budget and rollback process are selected.

Expected branch protection contexts after a successful run and merge are API CI / Required CI Gate and CodeQL / Analyze Python and Actions. The owner must configure branch protection and Actions administration settings in the repository UI, then re-read to confirm they are active. The connected integration cannot write those repository-admin settings.

## PR #14 current-head verification — 31 December 2026

Current candidate: `be9a85b772ee83c8d51fdbe82d801399e3b86d76` (PR #14, draft).

- API CI run `52996356866`: success.
- `API CI / Required CI Gate`: success.
- CodeQL run `52996356709`: success.
- PostgreSQL-backed API suite: 5 passed, 1 warning.
- Ruff, Bandit, dependency consistency, strict pip-audit and Python compile checks: passed.
- Gitleaks: passed; no secrets detected in the candidate commit range.
- Production Docker build: passed. Active application distributions were msgpack 1.2.4, setuptools 84.2.1 and urllib3 2.8.1. CI confirmed pip and ensurepip are absent from the runtime image.
- Trivy: passed; no high or critical findings reported for OS/library vulnerabilities in the final image.
- Review API returned no comments or unresolved review threads at the latest inspection. The PR remains draft; no merge was performed.

The earlier Trivy PURLs were traced to pip 26.2.2's bundled vendor tree in the official Python image. The final runtime now excludes pip and ensurepip, and the exact current-head Trivy scan is green. No vulnerability ignore rules were added.

**Owner action before merge:** the last known repository settings state had no ruleset for `main` and branch-protection write/read was unavailable to the connected integration. In GitHub, protect `main`, require PRs, and require `API CI / Required CI Gate` plus `CodeQL / Analyze Python and Actions`; block force-push/deletion, require conversation resolution, and use squash merge. Do not treat the checks as enforced until this rule is actually active.

## PR #14 hardening runs — findings

On commit `398afa0adcbc986fb4380243aaad7492e042a5cf`:

- API CI run `52984668746` failed on two Ruff findings: import `AsyncIterator` from `collections.abc` and remove quotes from the `Settings` return annotation. Those source fixes are now in the branch.
- Secret scanning passed: Gitleaks 8.30.1 downloaded and passed its pinned SHA-256 check, then found no secrets in the candidate commit range.
- Dependency Review failed with HTTP 403 from GitHub's dependency-review API; this is an access/API integration failure, not a clean dependency verdict. It is removed from the mandatory gate until the root cause is resolved.
- CodeQL run `52984668713` passed, analyzing Python and GitHub Actions.

API CI on commit `411edc2da97f3a3ac497a7ef37d231ecef42835e` passed dependency installation, pip check, Ruff, Bandit, strict pip-audit, compilation and PostgreSQL tests; Trivy then found five high-severity records for msgpack 1.1.2, setuptools 70.3.0 and urllib3 2.7.0. The image's active application distributions were newer, so the branch inspected the common layer and traced the PURLs to pip 26.2.2 bundled vendor dependencies. pip 26.2.2's official vendor manifest lists exactly those versions. The latest candidate upgrades pip for build-time use and removes pip plus ensurepip from the runtime image. Its fresh Trivy check is pending.

## Historical CI evidence

- PR #8 candidate cd33e3badf435d8f53516917955948d4073257c9: API CI run 52527929654 passed (5 passed, 1 warning); CodeQL run 52527929611 passed.
- PR #8 merge commit 2960a8d282a587deb8d1d489f06f05b1f4e4f591: API CI run 52528146814 passed; CodeQL run 52528146739 passed.
- PR #9 merge commit b1320f9cb20b52c8bdfaa21ae3d59d037eb0a43b: API CI run 52528907968 passed; CodeQL run 52528908092 passed.

Historical passing results apply only to their recorded commits.

## Immediate gates

1. Verify the current PR #14 candidate clears Trivy after pip and ensurepip are removed from the runtime image, with strict pip-audit, PostgreSQL tests, Docker build, Gitleaks and CodeQL passing on the exact latest head.
2. Review and merge the hardening PR only after its required checks pass; do not bypass queued or missing jobs.
3. Configure main branch protection and GitHub Actions settings in the repository UI, then re-read to confirm they are active.
4. Re-run PR #11, #12 and #13 against the hardened mainline before merge.
5. Complete independent review of the identity model and Firebase boundary, then approve schema design before creating migrations.
6. Select the backend hosting and media-storage design before building real CD deployment jobs.

## Engineering rule

Continue with audit → fix → verify → confirm → review → merge. Required checks must be successful on the exact merge candidate; queued, stale, cancelled, missing or skipped unexpectedly is not green.
