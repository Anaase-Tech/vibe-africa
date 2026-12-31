# CI/CD hardening and release strategy

**Status:** CI hardening proposed in branch ci/security-quality-gates-2026-12-31. Production deployment is intentionally not enabled.
**Date:** 31 December 2026

## 1. Security objective

Treat every pull request as untrusted input. Run independent quality and security controls with read-only credentials, fail closed when a required control fails or is missing, and merge only the exact commit whose checks and review evidence have been confirmed.

No finite CI pipeline proves that software is defect-free. This pipeline adds overlapping controls so that a mistake missed by one scanner has more chances to be caught. Human review, threat modelling, device tests and production monitoring remain necessary.

## 2. Proposed continuous-integration gates

The API CI workflow is designed to run for pull requests, pushes to main, merge-queue checks and a weekly scheduled scan.

| Gate | Control | Failure condition |
|---|---|---|
| API and PostgreSQL | Run the API test suite against PostgreSQL 18.7, not only SQLite. | Any failed test or unavailable database. |
| Code quality | Ruff linting and Python compilation. | Lint or compilation error. |
| Python security | Bandit scans application source. | Medium-or-higher severity finding at medium-or-higher confidence. |
| Dependency security | pip-audit checks a fully resolved, pinned requirements export of all installed third-party packages, excluding only the unpublished local application package. | Known vulnerability or dependency collection failure. |
| Dependency updates | Dependabot proposes Python, Docker and GitHub Actions updates. | Updates remain unreviewed or unresolved. |
| Secret detection | Gitleaks scans changed commits, with scheduled full-history scans. The downloaded CLI archive is verified against a pinned SHA-256 digest. | Any detected secret. |
| Container build | Build the production API Dockerfile on every candidate. | Build failure. |
| Container security | Trivy scans OS and library packages in the built image. | Fixable high or critical vulnerability. |
| CodeQL | Analyze Python and GitHub Actions workflow code with the extended security query suite. | CodeQL finding/check failure. |
| Required gate | Aggregate API, secret and dependency results into one stable status. | Any applicable job failed, cancelled or missing. |

The proposed required status checks for main are:

- API CI / Required CI Gate
- CodeQL / Analyze Python and Actions

Gitleaks is a dependency of the aggregate gate. CodeQL remains a separate required status, so the API gate cannot mask a failed static-analysis run.

### Action and token hardening

- Third-party actions are referenced by full commit SHA, with the reviewed release tag kept as a comment.
- Workflow and job permissions are read-only unless a specific job requires a narrow additional permission.
- Checkout uses persist-credentials: false.
- No PR workflow uses pull_request_target; untrusted pull-request code receives no deployment or Firebase credentials.
- Concurrency cancels stale runs for a branch or pull request, and jobs have timeouts.
- CI uses hosted runners and does not receive production secrets.
- The Gitleaks Action was not adopted because the repository belongs to an organization and that separate Action has an organization licensing requirement. CI instead downloads the Gitleaks CLI release and verifies its pinned artifact digest before execution.

### Container pip-vendor finding

The five Trivy findings were traced to the pip package bundled in the official Python 3.13.18 image. Its pip 26.2.2 vendor manifest includes msgpack 1.1.2, urllib3 2.7.0 and setuptools 70.3.0, matching the old package PURLs Trivy reported. The top-level application packages were already patched; the vulnerability was in pip's private vendor tree. The project now upgrades pip to 26.3.1 and setuptools to a fixed release during build, installs the application and checks dependencies, then removes pip, pip metadata and ensurepip from the final runtime image because the API does not need a package manager. CI asserts those tools are absent before Trivy scans the image. This is not considered resolved until the new scan passes.

Source evidence:
- pip 26.2.2 vendor manifest: https://raw.githubusercontent.com/pypa/pip/26.2.2/src/pip/_vendor/vendor.txt
- pip 26.3.1 vendor manifest: https://raw.githubusercontent.com/pypa/pip/26.3.1/src/pip/_vendor/vendor.txt

### Dependency Review API blocker

The first PR #14 run attempted the official Dependency Review action. GitHub returned HTTP 403 from the dependency-review API endpoint, so the action did not produce a dependency-risk assessment. It has been removed from the required workflow rather than treating the failure as a pass. The root cause remains unresolved and needs separate owner-side verification. Until the action completes successfully, use `pip-audit --strict --requirement` on a fully resolved `pip freeze` export of third-party packages (excluding only the unpublished local Vibe Africa package) and Dependabot alerts/updates. Reintroduce Dependency Review only after a successful test on this repository.

## 3. GitHub repository settings still required

Workflow files cannot, by themselves, make branch protection or organization security settings active. After the hardening PR is reviewed and merged, the repository owner must:

1. Protect main and require pull requests.
2. Require API CI / Required CI Gate and CodeQL / Analyze Python and Actions.
3. Require conversation resolution, block force pushes and branch deletion, and allow squash merging only.
4. Set the default GITHUB_TOKEN permission to read-only and restrict allowed Actions. Where supported, require actions to be pinned to full-length commit SHAs.
5. Enable the dependency graph, Dependabot alerts and Dependabot security updates.
6. Enable secret scanning and push protection where available on the repository's plan and visibility.
7. Keep environment and deployment credentials absent from CI. Add them only to a separately reviewed deployment workflow and protected environment.

The connected GitHub integration can inspect repository files and workflow results but does not expose the repository's branch-protection or Actions-administration write controls. Those settings must be applied in GitHub itself and then independently re-read to confirm they are active.

The project has one active founder/maintainer. A mandatory second-person approval would deadlock current delivery. Keep automated checks mandatory, document self-review and risk acceptance in every PR, and add a required independent reviewer when another trusted maintainer is available.

## 4. CD recommendation

Yes, Vibe Africa should have CD, but production auto-deployment is premature.

The current pipeline builds and scans the production API container. This is the safe first stage of delivery, but it does not publish an image or deploy a running service.

The deployment target for FastAPI, PostgreSQL, media storage and background workers has not been selected. No staging or production environment, database, host identity, budget, monitoring destination or rollback target is configured. A workflow that pretends to deploy without those decisions would be a fake success path.

### Staged CD design

**Stage A — candidate artifact (current):** every PR builds the container and scans it. No secrets, registry push or deployment.

**Stage B — staging delivery (after hosting selection):** on merge to main or a signed release candidate, build the image once, generate an SBOM, scan it, attest its provenance, publish it to an appropriately scoped registry, then deploy the immutable image digest to staging. Use workload identity/OIDC where the selected host supports it; do not place long-lived cloud keys in repository variables.

**Stage C — production promotion:** promote the exact tested staging digest; run database migration preflight and backup checks; require a protected-environment approval; deploy using a controlled rollout; run health, API and smoke tests; verify logs/metrics; and automatically halt promotion on failure. Rollback must select the previous immutable image digest and have a separately rehearsed database rollback/forward-fix plan.

Production must never deploy an unreviewed branch head, a floating latest image tag or an artifact that has not passed the release gates.

### Hosting-specific protections

When a hosting platform is selected, add the narrow integration required for that provider. A Google Cloud deployment should prefer workload identity federation from GitHub OIDC to a least-privilege service account. A different provider should use its corresponding short-lived identity mechanism where possible. Grant id-token: write only to the deployment/attestation job that needs it.

Protect staging and production as separate GitHub environments. Restrict eligible branches/tags and keep secrets environment-scoped. Confirm the GitHub plan supports the chosen environment protections after repository privacy is changed; required deployment reviewers and some protection rules have plan/visibility restrictions.

## 5. Additional hardening roadmap

Not yet included because the relevant product surfaces or migrations do not exist:

- Generate and commit a reproducible Python dependency lockfile; install production and CI dependencies from locked, hash-verified resolutions.
- Add coverage reporting and a justified coverage threshold after the current baseline is measured.
- Add PostgreSQL migration checks, rollback/forward-compatibility checks and concurrent identity-onboarding tests when migrations are introduced.
- Add fuzz/property tests and abuse/rate-limit tests for authentication, identity linking, uploads and payments.
- Add web/mobile lint, typecheck, build and dependency scanning when those applications enter the repository.
- Add Android instrumented and real-device acceptance for the Samsung Galaxy A04e.
- Add API contract, integration, load and resilience checks before public launch.
- Add an independent security review and periodic restore/incident exercises.

Every new control should have an owner, a meaningful failure condition and a tested remediation path. Avoid adding scanners that report noise and are routinely ignored.

## 6. Merge protocol

Continue the engineering protocol:

1. Audit: inspect the exact diff, workflow permissions, action pins, package additions and threat impact.
2. Fix: correct concrete findings; do not hide them with broad ignore rules.
3. Verify: run PostgreSQL CI, secret scan, pip-audit, CodeQL and container scanning on the exact head commit.
4. Confirm: inspect job results and logs, confirm the required branch rules are active, and verify the review conversation is complete.
5. Merge: use squash merge only after all required checks have passed.
6. Post-merge: confirm push checks on the merge commit and verify the expected repository state.

Queued, skipped unexpectedly, cancelled, missing or stale checks are not passes.
