# Data-domain baseline

This document defines conceptual domains, not a final schema. Exact tables, indexes, retention and migrations require dedicated ADRs and tests before implementation.

## Identity and access

- **Account:** human or organisation login identity, verification state, security settings and lifecycle.
- **Membership:** relationship between an account and a creator workspace or organisation, with explicit permissions.
- **Session:** refresh-token family, device/session metadata, expiry and revocation state.
- **Creator profile:** public-facing identity; may be linked to one or more accounts and workspaces.

A person may be both an audience member and a creator. Do not encode mutually exclusive `user`/`creator` strings as the sole authorization mechanism.

## Catalogue and rights

- **Work:** creative work identity and content type (recording, film/video, artwork).
- **Asset:** binary source or rendition; storage location, checksum, processing status and technical metadata.
- **Release:** published catalogue object and version.
- **Contributor:** person or organisation with a declared relationship to a work.
- **Rights grant:** rights holder, grantor, grantee, media/usage scope, territory, term, exclusivity, monetisation permission and supporting evidence.
- **Review decision:** moderation/rights outcome, reviewer, evidence references, timestamp and appeal state.

Rights are granular and time/territory bound. A creator's upload declaration alone is not sufficient evidence for every right needed to distribute a work.

## Audience and access

- **Follow:** account-to-creator relationship.
- **Library item:** user's saved reference to a published work.
- **Entitlement:** verified right for an account to access specified content under defined conditions.
- **Playback session:** short-lived access context with entitlement and delivery audit information.

## Finance

- **Payment event:** provider event with signature verification and idempotency key.
- **Ledger entry:** immutable debit/credit accounting event linked to source evidence.
- **Revenue rule:** versioned agreement for allocation, fees, taxes and adjustments.
- **Creator statement:** period-specific view of ledger results.
- **Payout:** instruction, provider reference, settlement status and reconciliation details.

Do not store raw card data. Do not treat a payment webhook as trusted until signature and replay protections are verified.

## Privacy and retention

Collect only information required for a defined purpose. Separate identity data, public profile data, rights documentation and financial records. Define retention/deletion rules, data-subject request workflows, data exports and audit access before launch. Legal requirements must be verified for each operating territory.
