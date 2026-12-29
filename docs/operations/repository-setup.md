# GitHub repository bootstrap

## Verified remote target

- Organization: `Anaase-Tech`
- Repository: `vibe-africa`
- URL: https://github.com/Anaase-Tech/vibe-africa
- Visibility: **Private**
- Default branch: `main`
- Connected GitHub identity has admin and push permission.
- The repository currently exists but is empty; the first source commit still needs to be pushed.

Do not change the repository to public as a workaround. Do not push this project into an unrelated repository.

## Push the prepared source

Extract `Vibe-Africa-Repository-Bootstrap.zip`, enter the extracted `vibe-africa` directory, and run the following from that directory. This archive contains the source tree but does not contain a Git history.

```bash
git init -b main
git add -A
git diff --cached --check
git status --short
git commit -m "chore: bootstrap Vibe Africa repository"
git remote add origin https://github.com/Anaase-Tech/vibe-africa.git
git push -u origin main
```

Set your Git commit name and email first if Git reports that your identity is unknown. Authenticate with GitHub using your own account; never paste a personal access token into source files, chat, shell history or a command shared with others.

Do not run `git remote add origin` twice. Do not push before the initial commit exists. The remote is intentionally empty, so no force push is needed.

## Initial branch and CI controls

After the first source push, configure `main` protection:

- Require pull requests before merging.
- Require the `API CI / API tests (PostgreSQL)` status check once it appears on the first push.
- Require conversation resolution.
- Block force pushes and branch deletion.
- Allow squash merging.
- Do not require a second approval until a real reviewer is available; the project currently has a single founder/maintainer.
- Restrict repository administration and Actions permissions to trusted maintainers.

Enable Dependabot security updates and ensure GitHub Actions workflows receive read-only permissions unless a workflow has a documented need for more.

## Remote bootstrap verification

Before the first implementation PR can be merged, verify all of the following against GitHub itself:

- Repository remains Private.
- `main` points to the expected bootstrap commit.
- All expected source and documentation files are present.
- GitHub Actions are enabled and the PostgreSQL-backed API CI workflow passes.
- Required status checks are selected in branch protection.
- No secrets, local environment files or generated caches are present in the repository.
