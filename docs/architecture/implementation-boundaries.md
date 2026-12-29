# Implementation boundaries and non-negotiable invariants

- The mobile and web clients are untrusted. The API owns permission, entitlement, rights, financial and publication decisions.
- User-supplied role names never grant permissions. Authorization is derived from server-side account, membership, permission and resource-ownership records.
- An uploaded binary is private and quarantined until validation, rights review and processing are complete.
- Content access is granted only after checking publication status, territory, rights term, age/access policy and entitlement.
- View, play, follow, earnings and popularity metrics are server-derived, abuse-aware events; clients cannot submit authoritative totals.
- Payment notifications are verified and idempotent. Financial history is append-only and reconciled.
- Operational health checks do not leak DSNs, credentials, internal hostnames or stack traces.
- Local test storage is not a production fallback. Production must use the configured PostgreSQL database.
- Feature flags may disable capabilities, but must not silently replace a missing integration with mock success.
