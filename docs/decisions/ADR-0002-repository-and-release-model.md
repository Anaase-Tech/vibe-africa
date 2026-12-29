# ADR-0002: Repository and release model

- **Status:** Accepted.
- **Date:** 29 December 2026

## Decision

Use one private monorepo named `Anaase-Tech/vibe-africa` as the initial single source of truth for mobile, web, API, infrastructure and documentation. Use `main` as the protected integration branch. All changes after bootstrap use pull requests and required checks.

## Rationale

A monorepo keeps product contracts, architecture, clients and backend changes reviewable together while the team is small. It reduces cross-repository version drift and makes the single-phone workflow easier to maintain.

## Controls

- Private visibility; not open source.
- No direct pushes to `main` after bootstrap.
- Require CI, at least one review where collaborators are available, and resolved review threads.
- Squash merge preferred for small feature branches.
- Release tags are created only from verified commits.
- Secrets are managed outside the repository.
