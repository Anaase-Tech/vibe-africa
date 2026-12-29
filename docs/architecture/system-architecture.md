# System architecture baseline

**Status:** initial baseline; detailed decisions are recorded as ADRs.

## Target topology

- **Android-first mobile client:** React Native with Expo and TypeScript. The first device acceptance target is the Samsung Galaxy A04e running Android 14. The client must remain lightweight and must not assume a laptop-class device.
- **Web client:** responsive TypeScript application for audience, creator and operations workflows. It will share API contracts and design tokens with mobile where appropriate.
- **API:** Python FastAPI service. All security-sensitive decisions are enforced server-side.
- **Primary database:** PostgreSQL. Use migrations for every schema change; no production in-memory datastore or silent fallback database.
- **Media storage:** private object storage for source files and processed renditions. Public delivery is through controlled, expiring access paths and a CDN.
- **Media processing:** asynchronous workers for validation, malware checks, transcoding, thumbnails and manifest generation. A work item has explicit states and retry/dead-letter behaviour.
- **Search and discovery:** added after reliable catalogue and event data exist. Search and ranking are separate capabilities.
- **Payments:** adapter boundary around a provider selected after due diligence. Provider webhooks are authenticated, idempotent and reconciled.
- **Observability:** structured logs, metrics, traces, error reporting and audit events, with sensitive fields redacted.

## Trust boundaries

1. Unauthenticated public requests.
2. Authenticated audience users.
3. Verified creators and their own workspaces.
4. Moderators and support operators.
5. Finance and rights administrators.
6. Platform administrators and infrastructure identities.

Access is denied by default. Creator access is a set of explicit permissions and ownership relationships, not a client-supplied role string. Privileged operations require server-side authorization and audit logging.

## Media lifecycle

`initiated → uploaded → quarantined → validated → rights_review → processing → ready → published`

Rejected, revoked, failed or taken-down states must be explicit and auditable. A record is not playable merely because a file exists in object storage. The platform must check publication state, rights, territory, time window, age/access policy and entitlement before issuing delivery access.

## Financial lifecycle

Payment provider events are verified and idempotently recorded. Financial events generate immutable ledger entries; corrections are compensating entries, not silent edits. Statements and payout instructions are derived from reconciled records. A creator's displayed estimate is not represented as settled money.

## Failure behaviour

- Database unavailable: readiness fails; protected operations fail closed.
- Rights unknown, expired or disputed: publication/playback denied pending review.
- Payment event unverified or duplicate: do not grant entitlement twice; preserve the event for investigation.
- Media processing failure: do not expose partial output; retry or route to an operator queue.
- External provider unavailable: return an explicit recoverable error; do not fabricate success.
