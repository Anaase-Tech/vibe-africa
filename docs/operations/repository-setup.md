# GitHub repository bootstrap and controls

## Verified remote target

- Organization: `Anaase-Tech`
- Repository: `vibe-africa`
- URL: https://github.com/Anaase-Tech/vibe-africa
- GitHub metadata currently reports visibility **Public**. This conflicts with accepted ADR-0002 (private repository). Restore private visibility in GitHub repository settings before treating this as a private development workspace.
- Default branch: `main`
- Connected GitHub identity: `Berima1`; repository metadata returned admin and push permission.
- Bootstrap completed on 29 December 2026 from the founder's Samsung Android device using Termux.
- Bootstrap commit: `eded9b84d7a3bffe0b07497ca91b2c6939e77719`.
- Latest application-code commit: `2960a8d282a587deb8d1d489f06f05b1f4e4f591`.
- Documentation-only PR #9 merge commit: `b1320f9cb20b52c8bdfaa21ae3d59d037eb0a43b`.

The initial push succeeded and `main` tracks `origin/main`. Do not repeat `git init`, add the same remote again, force-push, or overwrite the bootstrap history as part of routine setup.

## Bootstrap commands (historical reference only)

These commands describe the completed first push. They are not a request to run them again:

```bash
git init -b main
git add -A
git diff --cached --check
git status --short
git commit -m "chore: bootstrap Vibe Africa repository"
git remote add origin https://github.com/Anaase-Tech/vibe-africa.git
git push -u origin main
```

Authenticate with your own GitHub account. Never paste a personal access token into source files, chat, shell history or a command shared with others. Do not share `~/.config/gh/hosts.yml`; the GitHub CLI may store an authentication token there. Keep that file private and restrict its permissions.

## Verified CI state

- API CI and CodeQL workflows are active.
- Initial push runs failed before runner allocation. A minimal runner probe later passed on both push and pull-request events.
- A real PostgreSQL-backed API CI run exposed two test-isolation failures caused by inherited `VIBE_DATABASE_URL`.
- PR #8 fixed the tests, passed API CI (`5 passed, 1 warning`) and CodeQL, and was merged as `2960a8d282a587deb8d1d489f06f05b1f4e4f591`.
- Post-merge PR #8 checks: API CI run `52528146814` **success**; CodeQL run `52528146739` **success**.
- Post-merge documentation PR #9 checks: API CI run `52528907968` **success**; CodeQL run `52528908092` **success**.

See `engineering-status.md` for the complete diagnostic history and exact run IDs.

## Required `main` controls

GitHub branch metadata reports `protected: false` and protection `enabled: false`. Branch protection is **not active**. Configure it in GitHub repository settings:

- Require pull requests before merging.
- Require passing `API CI / API tests (PostgreSQL)` and CodeQL checks.
- Require conversation resolution.
- Block force pushes and branch deletion.
- Allow squash merging.
- Do not require a second approval until a real reviewer is available; the project currently has a single founder/maintainer.
- Restrict repository administration and Actions permissions to trusted maintainers.

Enable Dependabot security updates and keep GitHub Actions permissions read-only unless a workflow has a documented need for more.

## Next verification gates

Before product-feature PRs can be merged, verify all of the following against GitHub itself:

- Repository remains Private, in accordance with ADR-0002.
- `main` points to the expected verified history.
- PostgreSQL-backed API CI and CodeQL pass on the exact candidate commit.
- Required status checks and pull-request protections are active on `main`.
- No secrets, local environment files or generated caches are present in the repository.
