# ADR-0004: Firebase as a managed mobile-services layer

- **Status:** Proposed; backend token-verification proof of concept started, live Firebase validation and owner approval remain required.
- **Date:** 30 December 2026

## Context

Vibe Africa needs reliable Android and web identity, app integrity signals, push notifications and mobile diagnostics. Implementing every supporting service in the first-party API would add unnecessary operational work. The accepted platform architecture already selects FastAPI and PostgreSQL for business logic and the system of record.

## Proposed decision

Use Firebase selectively alongside FastAPI and PostgreSQL:

1. Evaluate Firebase Authentication as the leading candidate for user registration and sign-in. The client obtains Firebase ID tokens; FastAPI verifies each token server-side with the Firebase Admin SDK and maps the verified project issuer + UID to a local account identity.
2. Keep account status, creator workspaces, memberships, permissions, rights, entitlements and all financial records in PostgreSQL. Firebase custom claims and client values do not grant platform or workspace permissions.
3. Evaluate Firebase App Check as a separate app/device attestation signal for the custom API. Begin in monitoring mode and enforce only after real Android and web clients have been validated.
4. Use Firebase Cloud Messaging for asynchronous push notifications. A delivered notification never acts as proof of payment, publication, entitlement or other platform state.
5. Evaluate Crashlytics and Performance Monitoring when the mobile client exists. Enable Analytics only after privacy purpose and consent controls are defined.
6. Defer Cloud Storage for Firebase / Google Cloud Storage until the media pipeline, billing owner, region, private-bucket policy, upload authorization and cost controls are approved.
7. Do not use Cloud Firestore as the primary Vibe Africa database. It may be reconsidered for a bounded realtime feature only after a use-case and location/cost review.

## Ghana and affordability

Firebase Authentication documents Ghana among regions expected to have good phone-verification SMS delivery, while warning that network delivery is not guaranteed. Phone SMS is billed per message and requires billing. The currently published Identity Platform table lists Ghana at USD 0.23 per SMS (with the first ten SMS per day not billed under that model). Begin with email and/or federated sign-in; add Ghana phone OTP only after real network tests, an SMS region policy, rate limits and cost alerts.

Cloud Storage for Firebase now requires the pay-as-you-go Blaze plan for provisioning and continued access to buckets. No storage bucket or billing upgrade is authorized by this ADR.

## Security and operational consequences

- The backend remains the only authorization authority.
- Firebase ID token verification and optional revocation checks become an external dependency of authenticated API operations; failures must fail closed.
- Firebase service credentials must be provided by managed identity or secret management and never committed.
- App Check is defense in depth, not a replacement for authentication, authorization, rate limits or abuse monitoring.
- Project budgets/alerts are required before enabling billable services. Alerts do not guarantee a hard spend cap.
- Keep separate Firebase projects for development/test and production.
- The identity mapping uses issuer + subject so that provider migration does not require changing account IDs.

## Implementation progress — 30 December 2026

A backend-only proof-of-concept endpoint is now under development at `GET /auth/providers/firebase/identity`. It uses the Firebase Admin Python SDK to validate a client ID token, checks the configured issuer/audience/subject contract and defaults to revocation checking. It is intentionally not account registration or authorization: it does not create or link a local account, issue a Vibe Africa session, or grant creator permissions.

The SDK dependency and API boundary tests are part of the implementation PR. Automated test doubles do not replace a live test against an owner-created Firebase development project. No Firebase project, credential, billing configuration or production identity provider is claimed to be ready.

## Alternatives considered

- **Build all authentication and notifications inside FastAPI:** rejected as unnecessary initial operational scope.
- **Use Firebase Authentication and Firestore as the entire backend:** rejected because Vibe Africa's rights, memberships, entitlements and creator accounting domains need a relational system of record and explicit server-side business rules.
- **Use Firestore alongside PostgreSQL for overlapping account and finance state:** rejected because it creates dual-write and reconciliation risk without a defined bounded need.
- **Direct client uploads to public media storage:** rejected because upload ownership, quarantine, rights review, processing and publication must be server-controlled.

## Required proof of concept

Before accepting this ADR or adding a runtime dependency, record:
- A development Firebase project and environment separation, owned by the organization.
- A working sign-in on a real Android build, including recovery and account linking.
- Verified ID-token handling in FastAPI, including wrong-project, expired, revoked and disabled-user rejection.
- Ghana phone SMS delivery and real pricing tests if phone sign-in is requested.
- App Check development/release behaviour on the target Android device.
- Measured cost and operational ownership for any service that needs billing.

## References

- Firebase Authentication: https://firebase.google.com/docs/auth
- Firebase ID token verification: https://firebase.google.com/docs/auth/admin/verify-id-tokens
- Firebase Admin Python SDK: https://firebase.google.com/docs/reference/admin/python/firebase_admin.auth
- Firebase App Check custom backend: https://firebase.google.com/docs/app-check/custom-resource-backend
- Firebase Authentication limits: https://firebase.google.com/docs/auth/limits
- Firebase Authentication phone delivery FAQ: https://firebase.google.com/docs/auth/faq-and-troubleshooting
- Identity Platform pricing: https://cloud.google.com/identity-platform/pricing
- Firestore locations and pricing: https://firebase.google.com/docs/firestore/locations and https://firebase.google.com/docs/firestore/pricing
- Cloud Storage for Firebase billing requirements: https://firebase.google.com/docs/storage/faqs-storage-changes-announced-sept-2024
