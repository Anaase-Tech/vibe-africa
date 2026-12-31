# GitHub repository bootstrap and controls

## Verified remote target

- Organization: Anaase-Tech
- Repository: vibe-africa
- URL: https://github.com/Anaase-Tech/vibe-africa
- GitHub metadata currently reports visibility Public. This conflicts with accepted ADR-0002; the owner is handling privacy settings separately.
- Default branch: main
- Connected GitHub identity: Berima1; repository metadata returned admin and push permission.
- Bootstrap completed on 29 December 2026 from the founder's Samsung Android device using Termux.
- Bootstrap commit: eded9b84d7a3bffe0b07497ca91b2c6939e77719.
- Main commit at this baseline: 3a3ba8253e5a2d2b59a61ebcf12d8e23e54af26b.

Do not repeat git init, add the same remote again, force-push, or overwrite bootstrap history as part of routine setup.

## Required development workflow

1. Read the relevant product, architecture and security documents.
2. Record acceptance criteria.
3. Create a short-lived branch from the latest main.
4. Keep each pull request focused and reviewable.
5. Add positive, negative and authorization tests for changed behaviour.
6. Open a pull request with exact verification and rollback evidence.
7. Merge only after all required checks on the exact current head pass and review is complete.

Direct pushes to main and force-pushes to shared branches are prohibited. A queued, skipped unexpectedly, cancelled, missing or stale check is not a pass.

## Current CI controls and proposed hardening

The existing API CI and CodeQL workflows have historically caught real PostgreSQL test-isolation defects and passed on earlier verified commits. The next hardening proposal is in branch ci/security-quality-gates-2026-12-31.

The proposed CI gate adds PostgreSQL-backed API tests, Ruff, Bandit, pip-audit, Gitleaks secret scanning, a production Docker build and Trivy image scanning. The optional GitHub Dependency Review action was tested but returned HTTP 403 from the dependency-review API; it is excluded from the required gate until access is resolved. CodeQL is expanded to both Python and GitHub Actions workflow code. Workflow actions are pinned to full commit SHAs.

Proposed required checks after the hardening change is approved and merged:

- API CI / Required CI Gate
- CodeQL / Analyze Python and Actions

Do not configure required checks by guessing their names. First inspect a successful run and select the exact check contexts exposed by GitHub.

## Required main controls — owner action

The last verified branch metadata reported protected: false; the repository rulesets endpoint returned no configured rulesets. After the hardening PR is accepted, enable a ruleset or branch protection for main with:

- Require pull requests before merging.
- Require API CI / Required CI Gate and CodeQL / Analyze Python and Actions.
- Require conversation resolution.
- Block force pushes and branch deletion.
- Allow squash merging only.
- Require the branch to be up to date where practical; stale checks must not be reused.
- Keep default GITHUB_TOKEN permissions read-only.
- Restrict which GitHub Actions may run, and require full-SHA pinning where the plan supports it.
- Enable the dependency graph, Dependabot alerts and security updates.
- Enable secret scanning and push protection where supported by the repository's current plan and visibility.

The connected GitHub integration can update repository files and inspect checks, but it does not expose repository-administration write controls for branch protection or Actions settings. Apply these settings in GitHub and then verify them through the repository settings/API.

The project currently has one active founder/maintainer. Requiring a second approval would deadlock current delivery. Keep automated checks mandatory and record self-review/risk acceptance in every PR; add a trusted independent reviewer and a one-approval rule when another maintainer is available.

## CD and deployment controls

CD is not yet enabled. CI builds and scans the API container, but there is no selected FastAPI hosting target, staging or production environment, registry policy, deployed PostgreSQL service, secret identity or rollback target.

Do not add static cloud credentials to CI or deploy every push to production. After selecting hosting and validating budget, database, media storage, backups, health checks and rollback, add a separate staging deployment using short-lived OIDC/workload identity; promote the same immutable image digest to production behind a protected environment.

See docs/operations/ci-cd-hardening.md for pipeline design, expected required checks and the staged CD plan.

## Historical CI evidence

- PR #8 candidate cd33e3badf435d8f53516917955948d4073257c9: API CI run 52527929654 passed (5 tests passed, 1 warning); CodeQL run 52527929611 passed.
- PR #8 merge commit 2960a8d282a587deb8d1d489f06f05b1f4e4f591: API CI run 52528146814 passed; CodeQL run 52528146739 passed.
- Documentation-only PR #9 merge commit b1320f9cb20b52c8bdfaa21ae3d59d037eb0a43b: API CI run 52528907968 passed; CodeQL run 52528908092 passed.

These are historical results for those exact commits, not evidence that the current PR candidates have passed.

## Bootstrap commands (historical reference only)

These commands describe the completed first push. They are not a request to run them again:

    git init -b main
    git add -A
    git diff --cached --check
    git status --short
    git commit -m "chore: bootstrap Vibe Africa repository"
    git remote add origin https://github.com/Anaase-Tech/vibe-africa.git
    git push -u origin main

Authenticate with your own GitHub account. Never paste a personal access token into source files, chat, shell history or a command shared with others. Do not share ~/.config/gh/hosts.yml; the GitHub CLI may store an authentication token there. Keep that file private and restrict its permissions.
