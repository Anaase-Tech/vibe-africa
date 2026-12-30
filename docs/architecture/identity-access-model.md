# Identity and creator-workspace access model

**Status:** Proposed reference model; not a production schema.
**Date:** 30 December 2026
**Scope:** Account identity, creator workspaces, membership, authorization and audit boundaries.

This model expands the conceptual domains in `data-domain.md`. It is intended to guide a future migration and API implementation. It does not select an authentication vendor, define a legal identity/KYC process, or claim that account functionality exists.

## 1. Core distinctions

- **Account:** the platform's record for one human principal. An account can use audience features and participate in one or more creator workspaces at the same time.
- **Authentication identity:** the sign-in identity asserted by an authentication provider. It is linked to an account by the provider's stable issuer and subject, not by an email address or phone number.
- **Contact method:** a private email address or phone number used for communication, verification or recovery. Contact details are not public profile fields and are not stable authorization identifiers.
- **Creator workspace:** the tenant boundary for an individual creator or a team/organisation managing creative works.
- **Creator profile:** the public-facing page or identity associated with a workspace. A workspace may eventually manage more than one profile.
- **Membership:** the relationship between an account and a workspace, with explicit, server-controlled permissions.
- **Platform operator grant:** a separate, tightly controlled permission for moderation, support, rights, finance or infrastructure work. It is not a creator-workspace role.

A person may be both an audience member and a creator. Do not make `account_type`, `is_creator`, or a single `role` column the sole source of authorization.

## 2. Proposed relational model

The names below are logical entities. Column types, exact constraints, indexes and migration order must be finalized in a schema ADR and migration review.

| Entity | Minimum purpose and important fields |
|---|---|
| `accounts` | `id`, `status`, `created_at`, `updated_at`, optional `deleted_at`. Human principal and account lifecycle only. |
| `auth_identities` | `id`, `account_id`, `issuer`, `subject`, `created_at`, `last_authenticated_at`. Unique `(issuer, subject)`. Never store a provider password. |
| `account_contacts` | `id`, `account_id`, `kind`, `normalized_value`, `verified_at`, `is_primary`. Restrict reads; define uniqueness and change-confirmation policy before migration. |
| `creator_workspaces` | `id`, `kind` (`individual` or `team`), `status`, `created_by_account_id`, timestamps. Owns creator-side resources. |
| `workspace_memberships` | `id`, `workspace_id`, `account_id`, `status`, `created_at`, `revoked_at`. Unique active membership per account/workspace. |
| `workspace_membership_permissions` | `membership_id`, `permission_code`, grant metadata. Only server-defined permission codes are valid. |
| `creator_profiles` | `id`, `workspace_id`, `slug`, public display fields and publication status. Public profile data is separated from account contact data. |
| `platform_operator_grants` | `id`, `account_id`, `scope`, `status`, `granted_by`, `expires_at`, `revoked_at`. Reserved for privileged platform operations and subject to audit. |
| `audit_events` | actor, action, target, scope, timestamp, correlation ID and minimal evidence references. Append-only to application roles. |

### Relationship sketch

```text
Authentication provider
        |
        | (issuer, subject)
        v
  auth_identities ---- accounts
                           |
                           | account_id
                           v
                 workspace_memberships
                           |
                           v
                  creator_workspaces
                           |
                           +------ creator_profiles
                           |
                           +------ workspace resources
                                  (works, assets, releases)

accounts ---- platform_operator_grants
   |
   +--------- account_contacts

All sensitive actions ----------------> audit_events
```

The final PostgreSQL schema must use foreign keys and uniqueness constraints for identity mapping, membership and profile slugs. Workspace-owned rows must carry a workspace scope or have a verifiable ownership path. Database constraints are a second line of defence; the API must still authorize every request.

## 3. Authentication boundary

The identity-provider decision remains open. The selected provider must be assessed for Ghana and intended African markets, including email and phone verification, recovery, MFA/step-up options, abuse controls, pricing, availability, data handling, account export/deletion and a credible migration path.

The integration contract should be standards-based where supported (prefer OIDC; use an explicitly reviewed equivalent otherwise). For a mobile application, use an authorization-code flow with PKCE when the chosen provider supports it. The API must validate provider assertions server-side, including signature, permitted algorithm, issuer, audience, expiry and not-before claims, and must resolve the validated `(issuer, subject)` to an active local account.

Do not:
- trust a client-supplied `account_id`, `workspace_id`, email, phone number or role as proof of identity or permission;
- use an email address or phone number as the immutable account key;
- accept unsigned tokens, untrusted issuers or arbitrary audiences;
- store raw passwords or long-lived provider tokens in application tables;
- invent a successful login when the provider is unavailable.

Provider-managed sessions and any first-party session/refresh-token layer must be decided in a separate ADR. If Vibe Africa ever stores refresh-token material itself, only a one-way protected hash/family record is stored; raw refresh tokens are never persisted. Session expiry, rotation, reuse detection, revocation and device management require dedicated tests.

## 4. Authorization boundary

Every protected request follows this order:

1. Validate the authentication assertion and derive the actor from the verified provider identity.
2. Resolve the identity to a local account and require an allowed account state.
3. Resolve the resource's workspace from server-side data; do not trust a workspace ID as proof of membership.
4. Require an active membership and the specific permission needed for the action.
5. For content access, independently evaluate publication state, rights, territory, time window, age/access policy and entitlement.
6. Record sensitive actions in the audit trail, without logging credentials or unnecessary personal data.

A membership does not prove copyright ownership or grant audience playback rights. A creator's ability to edit a work does not prove that the platform has a distribution licence. Rights, publication and entitlement checks remain separate domain decisions.

Workspace permissions should be granular and server-defined. Candidate permission codes include `workspace.read`, `workspace.manage`, `members.invite`, `members.manage`, `profile.manage`, `catalogue.create`, `catalogue.edit`, `rights.submit` and `analytics.read`. Finance, payout, moderation and rights-administration permissions must have separate scopes and stronger controls; they are not implied by a general workspace role.

Platform staff privileges must not be inherited from creator membership. Sensitive platform actions require least privilege, explicit scope, expiry where practical, audit events and additional approval/step-up controls appropriate to the risk.

## 5. Lifecycle rules

### Account

Candidate states: `pending_verification`, `active`, `suspended`, `deletion_pending`, `deleted`.

- Only the approved verification process may activate an account.
- Suspended and deleted accounts cannot obtain new protected access.
- Security events such as credential recovery, identity replacement or suspected takeover trigger session revocation according to the selected provider/session design.
- Account deletion must not blindly cascade-delete rights evidence, financial records or audit history subject to an approved retention policy. Personal data should be minimized or erased where required after legal review.

### Workspace membership

Candidate states: `invited`, `active`, `suspended`, `revoked`.

- Invitations are bound to a workspace and intended recipient; they do not grant access until accepted and the account is verified.
- Permission grants and revocations are server-side, attributable and auditable.
- Removing a member takes effect immediately for subsequent authorization checks.
- Ownership transfer is an explicit, confirmed workflow. It must not be inferred from a display name or client role.

### Creator profile

A public profile can be published only through its own publication workflow. Hiding or suspending a profile does not delete the underlying account, workspace, works, rights records or financial evidence.

## 6. Data protection and operational requirements

- Keep login identifiers, contact details, identity-provider subjects and verification evidence out of public profile responses.
- Redact tokens, recovery codes, credentials and unnecessary personal data from logs and traces.
- Rate-limit registration, verification, sign-in, recovery, invitations and identity-change flows.
- Notify account owners of material security and membership changes through verified contact channels where available.
- Define purpose, retention, export, correction and deletion handling before real users are onboarded.
- Perform a privacy and legal review for each operating territory; do not collect government identity documents or perform KYC unless a specific feature and applicable requirement justify it.

## 7. Implementation gates

No account or creator sign-in feature should be marked implemented until all of the following are recorded:

1. Authentication provider and supported sign-in/recovery methods selected after due diligence.
2. Provider/session trust contract and token-validation tests approved.
3. PostgreSQL migration reviewed for constraints, indexes, tenancy and data retention.
4. Positive and negative authorization tests cover inactive accounts, cross-workspace access, revoked memberships, privilege escalation and forged client role fields.
5. Rate limits, audit events, recovery controls, privacy notices and incident handling are defined.
6. API integration tests pass against PostgreSQL, and the real Android client is tested on the Samsung Galaxy A04e.
7. No mock authentication or simulated success path remains in a release build.

**Deferred decisions:** provider/vendor, password versus passwordless method, exact MFA/step-up policy, session storage/rotation implementation, account-recovery service, creator verification evidence and any KYC obligations.
