# Contributing to Vibe Africa

Vibe Africa is a private, controlled product repository. Access is granted by the repository owner.

## Required workflow

1. Read the relevant product and architecture documents before changing behaviour.
2. Open an issue or record the approved work item and acceptance criteria.
3. Create a short-lived branch from the current `main`.
4. Make the smallest complete change. Do not mix unrelated refactors with feature work.
5. Add tests for changed behaviour, including negative and authorization cases where applicable.
6. Run the relevant test, lint, type and build commands locally.
7. Open a pull request with evidence, risk, migration and rollback notes.
8. Obtain review and passing required checks before merge.

Direct pushes to `main` are prohibited after bootstrap. Do not force-push shared branches. Never merge a PR whose required checks are missing, skipped unexpectedly or failing.

## Evidence in every PR

- What changed and why.
- Acceptance criteria and how each was verified.
- Exact commands and outcomes.
- Security, data, rights, privacy and migration implications.
- Screenshots or device logs only when they represent an actual tested build.
- Known limitations. Do not describe unimplemented work as complete.

## Dependency policy

Use supported, maintained dependencies. Record why each new runtime dependency is needed, check advisories and licenses, and update the lockfile in the same PR. Avoid adding packages for functionality available in the standard library or current stack.
