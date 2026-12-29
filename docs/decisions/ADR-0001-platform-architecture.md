# ADR-0001: Platform architecture baseline

- **Status:** Accepted as the initial engineering direction; vendor-specific and deployment decisions remain open.
- **Date:** 29 December 2026

## Context

Vibe Africa combines music, film, art, creator workspaces, media delivery, rights management and financial accounting. The product must support an Android-first path, a future web client, real server-side authorization and scalable media delivery. The founder works primarily from a Samsung Galaxy A04e and needs a lightweight, testable workflow.

## Decision

Use an API-centred architecture with:

- Expo/React Native + TypeScript for the Android-first mobile application.
- A responsive TypeScript web application as a separate client.
- FastAPI for backend APIs.
- PostgreSQL as the system-of-record database.
- Private object storage and asynchronous media processing for media binaries.
- A provider adapter boundary for payments; do not select or simulate a provider until due diligence is complete.

## Consequences

- Business logic, authorization, content rights and financial state remain server-owned.
- Clients consume versioned APIs and cannot authoritatively set creator status, entitlements, views, earnings or publication state.
- Media binaries are not stored in PostgreSQL.
- PostgreSQL integration, migrations, backup and restore testing are mandatory.
- Mobile and web may share API contracts but maintain appropriate platform interfaces.

## Alternatives considered

- **Firebase-only backend:** useful for rapid app workflows, but a relational rights, entitlement and accounting domain benefits from PostgreSQL constraints and transactions. Firebase may still be used for selected managed services only after a specific ADR.
- **Token-first monetisation:** rejected for the initial product path. Traditional payment, accounting, rights and creator payout flows must be proven first.
