# GitHub repository bootstrap and controls

## Verified remote target

- Organization: `Anaase-Tech`
- Repository: `vibe-africa`
- URL: https://github.com/Anaase-Tech/vibe-africa
- Visibility: **Private**
- Default branch: `main`
- Connected GitHub identity: `Berima1`; repository metadata returned admin and push permission.
- Bootstrap completed on 29 December 2026 from the founder's Samsung Android device using Termux.
- Verified bootstrap commit: `eded9b84d7a3bffe0b07497ca91b2c6939e77719`.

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

## Initial CI status

The API CI and CodeQL workflow files are committed and GitHub reports both workflows as active. Their first runs failed before any job step ran: the job records had no runner name, `runner_id: 0`, and an empty steps list. The log download was unavailable. One retry of each run also failed before any step started. CI is not yet green; see `engineering-status.md`.

## Required `main` controls

GitHub branch metadata currently reports `protected: false` and protection `enabled: false`. Branch protection is **not active**. Configure it in GitHub repository settings:

- Require pull requests before merging.
- Require passing `API CI / API tests (PostgreSQL)` and CodeQL checks once GitHub has reported their exact check names.
- Require conversation resolution.
- Block force pushes and branch deletion.
- Allow squash merging.
- Do not require a second approval until a real reviewer is available; the project currently has a single founder/maintainer.
- Restrict repository administration and Actions permissions to trusted maintainers.

Enable Dependabot security updates and keep GitHub Actions permissions read-only unless a workflow has a documented need for more.

## Next verification gates

Before the first product-feature PR can be merged, verify all of the following against GitHub itself:

- Repository remains Private and `main` points to the expected history.
- All expected source and documentation files are present.
- GitHub Actions can allocate runners and PostgreSQL-backed API CI and CodeQL both pass on the exact candidate commit.
- Required status checks and pull-request protections are active on `main`.
- No secrets, local environment files or generated caches are present in the repository.
