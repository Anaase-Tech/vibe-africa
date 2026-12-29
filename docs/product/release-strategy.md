# Release strategy

## Release 0 — Engineering foundation

Private repository, architecture and security baseline, automated checks, backend health/readiness, decision records and operational evidence.

**Exit:** repository protection is active; CI is green; real PostgreSQL integration is verified; no secrets or placeholder behaviour is present.

## Release 1 — Secure account and creator identity

Real registration, verification, sign-in, account recovery, creator application/verification, sessions, roles and authorization. No fake login or simulated authentication.

**Exit:** security review, abuse/rate-limit tests, recovery tests, privacy review and Android acceptance tests.

## Release 2 — Rights-aware catalogue and creator publishing

Metadata for music, film and art; rights documents and review; creator submission; moderation; publication and takedown.

**Exit:** rights workflow, audit trail, permission and territory enforcement tested end-to-end.

## Release 3 — Real media delivery

Secure upload, object storage, malware scanning, transcoding, adaptive streaming, CDN, access entitlements and observability.

**Exit:** real media pipeline verified with legally cleared test works, performance and security tests, failure recovery and device/network matrix.

## Release 4 — Monetisation and creator accounting

Subscriptions, payment processing, refunds, statements, revenue allocation and payouts.

**Exit:** selected licensed payment provider, approved commercial terms, verified webhooks, reconciliation, refund and dispute tests, creator payout controls and applicable legal/compliance review.

## Release 5 — Public launch and growth

Scale, recommendations, localisation, customer support, marketing, partnerships and geographic expansion.

**Exit:** full production-readiness sign-off, incident-response exercise, restore test, monitoring and capacity evidence.
