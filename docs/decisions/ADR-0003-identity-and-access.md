# ADR-0003: Provider-neutral identity and creator-workspace authorization

- **Status:** Proposed; this document does not authorize account-feature implementation.
- **Date:** 30 December 2026

## Context

Vibe Africa needs audience accounts, creator identities, creator teams, moderation and future financial operations. A single person may be both an audience member and a creator, and a creator may work with other people. The clients are untrusted and must not decide account roles, workspace membership, content rights or financial permissions.

The current repository contains only API liveness and database-backed readiness checks. No authentication provider has been selected, and account registration, creator profiles and authorization are not implemented.

## Proposed decision

1. Model a local human `account` separately from the provider's `authentication identity`. Resolve a verified identity by the stable `(issuer, subject)` pair; do not use email or phone as the account's immutable key.
2. Model creator activity through `creator_workspaces`, `workspace_memberships` and public `creator_profiles`. An account may belong to multiple workspaces and use both audience and creator features.
3. Enforce permissions in the FastAPI service using server-defined permission codes, active membership, resource ownership and explicit platform-operator grants. A client-supplied role or workspace ID never grants access.
4. Keep creator membership separate from copyright, publication, territory and audience-entitlement decisions. These checks remain independent.
5. Keep the authentication provider and session implementation vendor-neutral until due diligence is completed. Prefer OIDC or an explicitly reviewed equivalent; require server-side token validation. Decide provider-specific flows, session storage, recovery and MFA in a follow-on ADR.
6. Keep privileged platform operations separate from creator workspaces, least-privileged, auditable and appropriately time-bound.
7. Treat account and membership lifecycle changes as security-sensitive events, including revocation and audit requirements.

## Consequences

- The schema will use separate identity, account, workspace, membership and permission records rather than one `users.role` field.
- The model supports creators working alone or as teams without making the audience and creator identities mutually exclusive.
- Authorization has a clear tenant boundary and can be tested for cross-workspace access.
- Provider integration and session lifecycle remain explicit prerequisites; no fake or temporary login implementation is permitted.
- Rights, entitlements, moderation and finance remain separately governed domains.

## Alternatives considered

- **One account with a single `role` column:** rejected because it prevents a person from safely being both an audience member and a creator and does not represent team membership.
- **Use email/phone as the authorization key:** rejected because contact details can change, be unverified or be recycled by providers.
- **Trust provider/client role claims as the source of permissions:** rejected because platform and workspace privileges must be controlled locally and can be revoked immediately.
- **Build custom password and session handling before provider due diligence:** deferred due to recovery, abuse, MFA, token lifecycle and operational burden.
- **Merge creator membership with content rights:** rejected because permission to edit a creator workspace is not proof of copyright or distribution rights.

## Required follow-on work

Before implementation, the owner must review this proposed model and a separate provider-selection ADR must record provider capabilities, cost, market coverage, data handling, migration/export, sign-in methods and recovery. A schema/migration ADR must then pin exact table constraints and indexes. Implementation begins only after those decisions and the security test plan are approved.

See `docs/architecture/identity-access-model.md` for the proposed entity model, authorization flow, lifecycle and implementation gates.
