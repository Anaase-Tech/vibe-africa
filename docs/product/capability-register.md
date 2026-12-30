# Capability register

Statuses are intentionally strict: **Implemented** means code exists and has been tested; **In progress** means active work with evidence; **Planned** means not implemented; **Blocked** means a prerequisite prevents safe implementation.

| Capability | Status | Release gate / evidence required |
|---|---|---|
| API liveness endpoint | Implemented | Unit test passes |
| Database-backed readiness check | Implemented | SQLite local integration test passes; PostgreSQL CI/infrastructure verification remains required |
| Firebase ID-token verification boundary | In progress | Automated boundary tests; live Firebase development project, credentials and signed-token test still required |
| Listener account registration and sign-in | Planned | Real client SDK flow, local PostgreSQL account/identity mapping, email/phone verification, abuse controls, recovery and tests |
| Creator account and profile | Planned | Verified ownership and role/permission model |
| User follows and library | Planned | Authenticated API, privacy controls and tests |
| Music catalogue and metadata | Planned | Rights records, metadata validation, ingestion workflow |
| Film catalogue and metadata | Planned | Rights records, age/territory policy, metadata validation |
| Art portfolio and works | Planned | Creator rights and publication workflow |
| Media upload and processing | Planned | Real object storage, upload authorization, malware scanning, transcoding, moderation and failure recovery |
| Audio/video playback | Planned | Rights-aware manifests, adaptive streaming, CDN, access control and device testing |
| Search and discovery | Planned | Production index, relevance evaluation and abuse controls |
| Recommendations | Planned | Consent-aware signals, transparency, bias evaluation and opt-out controls |
| Subscriptions and entitlements | Planned | Selected provider, tested recurring billing, webhook verification, cancellation and refund paths |
| Creator earnings and royalties | Planned | Written revenue rules, immutable accounting entries, reconciliation and dispute process |
| Creator payouts | Blocked | Provider selection, onboarding/KYC requirements, compliance and settlement tests |
| Content moderation and takedown | Planned | Policy, staffing, evidence retention, appeals and rights workflows |
| Admin and audit tooling | Planned | Least-privilege roles, immutable audit trail and access reviews |
| Ghana/Africa payment methods | Blocked | Current provider due diligence, regulatory review and real test/live merchant accounts |
| GH GOLD / token integration | Deferred | Not part of the launch critical path; separate legal, security, custody and user-value review required |
| Offline access | Planned | Explicit entitlement model, encrypted local storage, expiry and device acceptance tests |
| Languages/localisation | Planned | English first; language expansion driven by validated demand and reviewed translations |
| Production deployment | Blocked | All readiness gates in `../operations/production-readiness.md` |

No row marked Planned or Blocked may be represented in user-facing materials as a live capability.
