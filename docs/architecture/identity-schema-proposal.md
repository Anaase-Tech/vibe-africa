# PostgreSQL identity and creator-workspace schema proposal

**Status:** Proposed design only; no production schema or migration is authorized.
**Date:** 30 December 2026
**Depends on:** Proposed ADR-0003 (identity/access model) and the PostgreSQL system-of-record baseline.

## 1. Purpose and non-goals

This proposal converts the conceptual identity model into a reviewable PostgreSQL design. It is intended to expose keys, constraints, tenant boundaries, lifecycle semantics and migration gates before any tables are created.

It does not:
- authorize account registration or creator onboarding implementation;
- select Firebase as the final identity provider;
- choose a first-party session or refresh-token implementation;
- create SQLAlchemy models, Alembic revisions or database objects;
- define financial, KYC, rights or audience-entitlement schemas.

PostgreSQL remains the authoritative store for Vibe Africa accounts and platform-owned authorization. A provider proves an external identity; it does not own Vibe Africa account status or permissions.

## 2. Design principles

1. **Stable identity:** resolve an identity only by the exact canonical provider issuer and opaque subject pair. Email and phone are contact data, never fallback account keys.
2. **Database-enforced uniqueness:** represent identity and membership invariants with unique constraints, not check-then-insert application logic.
3. **Tenant isolation:** creator-owned resources resolve to one workspace on the server; a client-supplied workspace ID is only a resource locator, never proof of access.
4. **Separation of concerns:** account, authentication identity, contact method, creator workspace, membership, content rights, audience entitlement and platform operations are distinct concepts.
5. **Revocation is explicit:** account state, identity-link state and membership/permission revocation must be checked on each protected request.
6. **No destructive convenience cascades:** security, rights, financial and audit evidence must not disappear because an account or workspace is removed.
7. **Portable PostgreSQL:** avoid unnecessary extensions and provider-specific columns in the core account model. Use application-generated UUIDs and ordinary PostgreSQL types in the first migration.
8. **Auditable transitions:** security-sensitive changes have an actor, timestamp, reason/reference and correlation ID; audit records exclude secrets and unnecessary personal data.

## 3. Proposed relational entities

The names and columns below are proposed logical contracts. Exact SQLAlchemy mappings, migration names and database constraints require a later implementation PR.

| Table | Proposed key fields | Purpose |
|---|---|---|
| `accounts` | `id UUID PK`, `status`, `created_at`, `updated_at`, optional `deleted_at` | Local human principal and account lifecycle. |
| `auth_identities` | `id UUID PK`, `account_id FK`, `issuer`, `subject`, `status`, `linked_at`, optional `unlinked_at`, `last_authenticated_at` | Provider-independent mapping from verified identity to account. |
| `account_contacts` | `id UUID PK`, `account_id FK`, `kind`, `normalized_value`, optional `verified_at`, `is_primary` | Private email/phone/contact methods, separate from public profile data. |
| `creator_workspaces` | `id UUID PK`, `kind`, `status`, `created_by_account_id FK`, timestamps | Individual or team creator tenant. |
| `workspace_memberships` | `id UUID PK`, `workspace_id FK`, `account_id FK`, `status`, `created_at`, optional `revoked_at` | Current and historical account/workspace relationship. |
| `workspace_invitations` | `id UUID PK`, `workspace_id FK`, `recipient_contact`, `token_hash`, `invited_by_account_id FK`, `expires_at`, `accepted_at`, `revoked_at` | Time-limited onboarding invitation; only a token hash is stored. |
| `workspace_permission_grants` | `id UUID PK`, `membership_id FK`, `permission_code`, `granted_by_account_id FK`, `granted_at`, optional `expires_at`, `revoked_at`, `revoked_by_account_id FK` | Explicit server-controlled permission grants and revocation history. |
| `creator_profiles` | `id UUID PK`, `workspace_id FK`, `slug`, `status`, public display fields, timestamps | Public presentation of a workspace; never stores private login contacts. |
| `platform_operator_grants` | `id UUID PK`, `account_id FK`, `scope`, `status`, `granted_by_account_id FK`, `granted_at`, optional expiry/revocation fields | Separate, scoped staff/operator privileges. |
| `audit_events` | `id UUID PK`, actor/scope/action/target fields, `occurred_at`, `correlation_id`, constrained `metadata JSONB` | Append-only security and administrative evidence. |

A person can be an audience member and a creator at once, and can belong to several workspaces. A creator workspace may manage more than one public profile. None of these relationships is represented by a single global `role` or `account_type` field.

## 4. Keys, constraints and indexes

### Accounts and authentication identities

- Use application-generated UUID primary keys. Use `TIMESTAMPTZ` for event times and UTC at service boundaries.
- `accounts.status` is constrained to the reviewed lifecycle vocabulary: `pending_verification`, `active`, `suspended`, `deletion_pending`, `deleted`.
- `auth_identities.issuer` and `subject` are non-empty text values. The API canonicalizes the issuer according to the provider configuration and treats the subject as opaque and case-sensitive.
- Enforce a global unique constraint on `(issuer, subject)`, including unlinked historical identities. An identity must never silently migrate to another account after unlinking.
- Enforce a foreign key from `auth_identities.account_id` to `accounts.id`. Account deletion must not cascade-delete identity evidence.
- An account may have several provider identities. Linking a new identity requires an authenticated active account session, proof of control of the new provider identity, and an explicit linking workflow.
- A verified provider response is resolved by issuer + subject inside a transaction. Never find or merge accounts by matching email, phone number or display name.
- For concurrent first sign-in, rely on the unique identity constraint. If an insert races, re-read the identity and resolve the already-linked account; do not create a second account or merge two accounts.

### Contact methods

- Store private normalized contact values separately from provider identity keys. Restrict column-level and API response access.
- Define normalization and verification policy before migration; do not assume a single email or phone normalization rule is valid in every territory.
- Do not impose global uniqueness on phone/email in the first schema proposal. Family/shared contact methods, provider aliasing and account recovery policy need product and abuse review before such a constraint is safe.
- Do not use an unverified contact method for sign-in, recovery, notification of sensitive changes or account linking.

### Workspaces, memberships and invitations

- `creator_workspaces.kind` is constrained to `individual` or `team`; workspace status is separately constrained.
- Enforce unique `(workspace_id, account_id)` on `workspace_memberships`. Keep one durable membership row and transition its state; do not create repeated active rows for each invitation or rejoin.
- Membership states are constrained to `active`, `suspended` or `revoked`. Invitation states (`pending`, `accepted`, `expired`, `revoked`) live only in `workspace_invitations`; an invitation is not a membership and never grants access before acceptance.
- Store only a cryptographic hash of invitation tokens. Enforce unique token hashes, expiry and one-time acceptance; never log or persist the raw token.
- Permission codes are stable server-defined identifiers. The client cannot create arbitrary codes or self-grant permissions.
- Use a partial unique index to prevent duplicate open grants for the same membership and permission code (where `revoked_at IS NULL`). Expiry is checked at authorization time; an expired grant is not valid. Before issuing a replacement grant, close the expired row by setting `revoked_at` (with an expiry/closure reason in the audit event) in the same transaction, then insert the new grant. This avoids a time-dependent partial-index predicate.
- Index `workspace_memberships(account_id, status)`, `workspace_permission_grants(membership_id, permission_code)` and invitation expiry/lookup paths.

### Creator profiles and platform privileges

- Creator profiles reference a workspace with a restrictive foreign key. The public slug is normalized to lowercase by the application and globally unique; do not require the PostgreSQL `citext` extension for the first migration.
- Profile publication is a separate state transition. A profile's public state does not determine account status or content rights.
- Platform operator grants are separate from workspace membership. Store scope, grantor, expiry and revocation; sensitive scopes require explicit approval and stronger controls.
- No operator permission is inferred from a creator workspace permission.

### Audit events

- Record actor type, nullable actor account, optional workspace, stable action code, target type/identifier, timestamp, correlation ID and an allowlisted metadata object.
- Never record bearer tokens, refresh tokens, OTPs, passwords, invitation secrets, full contact values or unnecessary provider claims.
- Application database roles should have INSERT and SELECT access only for audit events. UPDATE/DELETE should be denied; any retention purge is a separately authorized operational process with evidence.
- Define retention and tamper-evidence requirements before production. A normal table with denied writes is not, by itself, proof of immutable storage.

## 5. Authorization query contract

Every protected creator request must resolve authorization on the server in one request-scoped transaction or a consistent transaction boundary:

1. Verify the provider assertion (or the separately approved first-party session).
2. Resolve exact `(issuer, subject)` to a linked identity and active local account.
3. Resolve the target resource to its owning workspace from database state.
4. Require an active membership in that workspace.
5. Require the exact permission code, and reject expired or revoked grants.
6. Independently enforce rights, publication state, territory/time rules and audience entitlement where the requested action needs them.
7. Emit an audit event for sensitive changes.

A user-supplied `account_id`, `workspace_id`, profile ID or role string is never an authorization decision. Cross-workspace negative tests are mandatory. PostgreSQL row-level security may be evaluated later, after database roles, connection pooling and transaction-local identity context are designed; this proposal does not claim RLS is configured.

## 6. Identity lifecycle and linking transactions

- **First sign-in:** after provider verification, create the local account and identity mapping in one database transaction. Only create an account after the provider proof is valid.
- **Repeat sign-in:** find the linked identity by the unique issuer + subject pair, then check account status. Do not auto-reactivate suspended or deleted accounts.
- **Link another provider:** require recent authentication to the existing account plus a fresh proof from the new provider. Insert the identity under the same account in a transaction. A uniqueness conflict is an explicit conflict, not a reason to merge accounts.
- **Unlink a provider:** require an alternative usable sign-in method/recovery path, step-up authentication, explicit confirmation and audit. Retain the identity row as unlinked so it cannot be silently claimed by another account.
- **Account merge:** not supported by the initial schema. Any future merge needs proof of control of both accounts, conflict resolution for workspaces/rights/finance, dual audit and an owner-approved ADR.
- **Membership revocation:** update membership/permission state transactionally and require every subsequent authorization check to observe the revocation. Expired permission-grant rows must be explicitly closed before a replacement grant is created.
- **Invitation acceptance:** validate token hash, expiry, recipient control and workspace status; create/reactivate membership and assign only the explicitly approved starter permission set in one transaction.

## 7. Deletion, retention and privacy

- Use `ON DELETE RESTRICT` or equivalent deliberate handling for identity, workspace, rights, finance and audit relationships; do not use blanket `ON DELETE CASCADE` from accounts.
- Account deletion is a workflow, not a SQL delete. It must revoke access, remove or pseudonymize personal data under an approved retention policy, and preserve records that have a documented legal/financial/security retention basis.
- Public creator profile fields are kept apart from private contacts and authentication identifiers.
- Data export, correction, deletion, contact replacement and identity unlinking require explicit service workflows and audit evidence.
- The retention period, lawful basis and territory-specific obligations remain legal/product decisions, not defaults invented by this schema proposal.

## 8. Migration and implementation sequence

No migration should be generated until ADR-0003 is reviewed, ADR-0005 is approved and the authentication/session decisions are recorded.

Proposed order after approval:

1. Select and pin the migration tool (Alembic is the SQLAlchemy-compatible candidate; it is not currently a declared API dependency).
2. Add `accounts` and `auth_identities` with issuer/subject uniqueness and status constraints.
3. Add private `account_contacts` with deliberately limited access.
4. Add `creator_workspaces`, `workspace_memberships`, invitations and permission grants.
5. Add `creator_profiles`, operator grants and audit events.
6. Add data-access repositories and transaction boundaries; do not expose tables directly through generic CRUD endpoints.
7. Add PostgreSQL integration tests, concurrent identity-onboarding tests and negative authorization tests before enabling any user-facing flow.

Each revision must be reversible where safe, reviewed for locking/availability impact, and tested against the same PostgreSQL major version used by CI. Destructive or privacy-sensitive data transformations need a separate reviewed plan.

## 9. Required test matrix

- One provider identity maps to exactly one local account.
- The same account can link multiple providers; one provider identity cannot link to two accounts.
- Concurrent first sign-in cannot create duplicate accounts or identity rows.
- Email/phone collision does not auto-link or merge two accounts.
- Suspended, deletion-pending and deleted accounts cannot authenticate to protected routes.
- Revoked/unlinked identities cannot authenticate.
- A member can access only a workspace where membership is active and the exact permission is granted.
- Cross-workspace IDs, forged roles and client-supplied account identifiers do not bypass authorization.
- Expired/revoked permission grants and expired/replayed invitations are rejected.
- Membership removal takes effect for the next authorization check.
- Audit events are produced for linking, unlinking, role/permission changes, invitations and operator grants without leaking secrets.
- Account deletion does not erase finance, rights or audit evidence that must be retained.
- Tests run against PostgreSQL, not SQLite substitutes for uniqueness, partial indexes, JSONB or locking behaviour.

The API must also be exercised on the Samsung Galaxy A04e after a genuine client is implemented; database tests alone do not prove the Android sign-in lifecycle.

## 10. Open decisions before implementation

- Final authentication provider and issuer canonicalization contract.
- Provider linking/unlinking, multi-factor and account recovery policy.
- Whether the first release uses provider-managed sessions only or adds a first-party session system.
- Final account/workspace status vocabulary and creator ownership-transfer workflow.
- Permission catalogue and which actions require step-up or dual approval.
- Contact normalization, uniqueness, primary-contact and change-confirmation rules.
- Account deletion, privacy retention and audit retention periods for each launch territory.
- Database roles, connection pooling and whether PostgreSQL row-level security is warranted.
- Migration tooling, lockfile generation and production deployment strategy.

**Implementation gate:** this proposal is a review artifact. It does not constitute approval to create tables, run migrations, collect personal data or onboard real users.
