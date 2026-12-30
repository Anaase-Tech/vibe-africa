# ADR-0005: PostgreSQL identity and creator-workspace schema

- **Status:** Proposed; documentation only. No migration or account implementation is authorized.
- **Date:** 30 December 2026
- **Depends on:** Review of proposed ADR-0003 and approval of the authentication/session trust contract.

## Context

The data-domain and system-architecture baselines select PostgreSQL as the platform system of record and require dedicated schema/migration decisions before implementation. Proposed ADR-0003 separates local accounts, external authentication identities, creator workspaces, memberships and permissions. Those concepts need database-level uniqueness, lifecycle and tenant-boundary rules before a production schema is written.

The API currently has no account tables, identity-mapping tables, migration framework or user-facing account flow. Firebase ID-token verification is a separate candidate boundary and does not create a local account or authorize platform actions.

## Proposed decision

1. Use PostgreSQL as the authoritative database for local accounts and platform-owned access control.
2. Keep `accounts`, `auth_identities`, private `account_contacts`, `creator_workspaces`, `workspace_memberships`, `workspace_invitations`, `workspace_permission_grants`, `creator_profiles`, `platform_operator_grants` and `audit_events` as distinct logical tables.
3. Resolve a provider identity by the exact canonical `(issuer, subject)` pair. Enforce global uniqueness for that pair, retain unlinked historical identity rows, and never use email/phone matching for automatic linking or account merge.
4. Use database constraints for uniqueness and foreign-key integrity. Use restrictive delete semantics for identity, workspace and audit relationships; account deletion is an approved workflow, not a cascade delete.
5. Model creator access through active workspace membership plus explicit, server-defined, non-expired permission grants. Keep platform-operator grants separate and independently auditable.
6. Store only a cryptographic hash of invitation tokens, with expiry and one-time acceptance semantics. Never store or log raw invitation secrets.
7. Keep public creator profiles separate from private account contacts and authentication identifiers. Do not impose global email/phone uniqueness until contact and recovery policies are reviewed.
8. Make audit events append-only for application database roles; define retention and tamper-evidence requirements before production.
9. Use application-generated UUIDs, `TIMESTAMPTZ`, ordinary PostgreSQL types and minimal JSONB metadata to avoid unnecessary extensions in the first schema.
10. Select and pin a migration tool before implementation. Alembic is the SQLAlchemy-compatible candidate, but is not currently declared as an API dependency.
11. Do not implement first-party sessions, refresh-token storage, account merging, KYC or row-level security under this ADR; each requires a separate decision and threat review.
12. Require PostgreSQL integration tests for identity uniqueness, concurrent first sign-in, revocation, membership authorization, cross-workspace denial, invitation replay and audit behaviour before any user-facing registration flow ships.
13. Keep invitations separate from memberships: pending, accepted, expired and revoked invitation states never grant access by themselves. Memberships use active, suspended or revoked states. Expired permission grants must be explicitly closed and audited before a replacement grant is inserted.

## Consequences

- Local accounts remain independent from Firebase or another future provider.
- Provider migration is possible without using mutable contact details as primary identifiers.
- Creator teams and multi-workspace membership fit the model without mutually exclusive user/creator roles.
- The database can enforce key integrity and duplicate-prevention while FastAPI remains responsible for request-level authorization.
- Invitation, membership, permission and audit lifecycles can be inspected and revoked explicitly.
- The schema is more deliberate than a single generic users table; implementation needs a reviewed migration sequence and repository layer.
- The model does not by itself prove legal ownership, copyright, distribution rights, audience entitlements or settlement rights.

## Alternatives considered

- **One `users` table with a role field:** rejected; it cannot safely represent dual audience/creator use, teams or multiple workspaces.
- **Email/phone as the local identity key:** rejected; contact data can be changed, unverified, shared or recycled.
- **Store workspace roles in Firebase custom claims:** rejected as the authoritative source; local permissions must be revocable and checked against PostgreSQL.
- **Firestore as the core identity database:** rejected under the current PostgreSQL system-of-record baseline; it would duplicate relational identity, membership and financial state.
- **Create all application tables at once:** rejected; migrations should follow reviewed domain boundaries and tested API use cases.
- **Implement account/session flows before provider and recovery review:** deferred due to account takeover, linking and recovery risks.

## Required approval gates

Before implementation begins:

1. Review and accept (or amend) ADR-0003 identity and access semantics.
2. Select the authentication provider and document exact issuer/subject validation and account-linking/recovery behaviour.
3. Decide provider-managed versus first-party session behaviour in a separate ADR.
4. Approve account, workspace and permission lifecycle vocabulary.
5. Select the migration tool and lock dependency versions.
6. Review privacy, retention, deletion and audit requirements for the initial launch territories.
7. Approve the PostgreSQL migration/test plan and negative authorization matrix.

## Scope boundary

This ADR is a proposed design only. It creates no table, migration, model, endpoint or Firebase resource. It must not be described as implemented until a separately reviewed implementation PR passes PostgreSQL CI and security review.

See `docs/architecture/identity-schema-proposal.md` for the proposed entities, constraints, transaction flows, tests and open decisions.
