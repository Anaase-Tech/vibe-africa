# Firebase integration boundaries and recommendation

**Status:** Proposed architecture recommendation; no Firebase project, provider integration or billable resource is configured by this document.
**Date:** 30 December 2026

## Recommendation

Use Firebase as a managed mobile-services layer alongside the existing FastAPI and PostgreSQL architecture. Treat Firebase Authentication as the leading candidate for user authentication, subject to a real Ghana-focused proof of concept and provider configuration review.

Keep PostgreSQL as Vibe Africa's authoritative system of record. Firebase must not silently replace the accepted relational data model or become a second source of truth for accounts, creator memberships, content rights, entitlements, creator earnings or the financial ledger.

## Proposed service allocation

| Service | Proposed use | Boundary |
|---|---| 
| Firebase Authentication | Registration and sign-in, initially with email/password and supported federated sign-in. Evaluate phone OTP after delivery and cost tests. | Proves an external identity. It does not grant Vibe Africa roles or workspace permissions. |
| Firebase Admin SDK | Verify Firebase ID tokens in FastAPI and perform selected administrative operations. | Server-only credentials; validate tokens before resolving the local account. |
| Firebase App Check | Attest Android and web app requests to the custom FastAPI API. | A separate anti-abuse signal, not authentication, authorization or a guarantee that requests are safe. |
| Firebase Cloud Messaging | Device notifications for account, creator and audience events. | Delivery is best-effort/asynchronous; notification payloads are not authoritative records. |
| Crashlytics / Performance Monitoring | Mobile crash and performance diagnostics after the client workstream starts. | Minimize and redact personal data; review consent and telemetry settings. |
| Firebase Analytics | Optional product measurement. | Not enabled until purpose, consent, data retention and privacy controls are approved. |
| Cloud Storage / Google Cloud Storage | Candidate private media object storage after cost, region, IAM, lifecycle and media-pipeline review. | Upload authorization and publication remain FastAPI-owned; originals enter quarantine. |
| Cloud Firestore | Not selected for core platform records. Consider later only for a clearly bounded realtime feature if it provides material value. | Never duplicate authoritative relational state or financial records. |

## Authentication trust contract

1. The Android or web client signs in through the Firebase Authentication SDK.
2. The client sends its Firebase ID token to FastAPI using an authorization bearer token.
3. FastAPI verifies the token with the Firebase Admin SDK for the configured project. Verification must reject malformed, expired, incorrectly signed, wrong-project, wrong-tenant or disabled-user credentials. Revocation checks must be used where required by the session-risk policy.
4. The API maps the verified Firebase project issuer and stable Firebase UID to a local `auth_identities` record using the existing proposed identity model.
5. The API loads the local account and checks account status, workspace membership, resource ownership and the exact permission required for the operation.
6. Rights, publication, territory, age policy and audience entitlement checks remain independent.

Do not authorize from a client-supplied UID, email, phone number, workspace ID, role or Firebase custom claim. Do not store a Firebase service-account JSON key in Git, app bundles, CI logs or chat. Prefer workload identity or managed service credentials in the selected hosting environment; otherwise use a narrowly scoped secret manager entry and a documented rotation procedure.

The local identity mapping remains provider-shaped but portable: issuer + subject. This makes a future migration away from Firebase possible without using email or phone as a permanent identifier.

## Current API proof-of-concept boundary

A backend-only verification slice is being implemented in `services/api`:

- `GET /auth/providers/firebase/identity` accepts a Firebase ID token in the HTTP Bearer authorization header.
- The Firebase Admin Python SDK verifies the token signature, expiry and configured project. Revocation/disabled-user checking is enabled by default and can be configured explicitly.
- The API then checks the expected Firebase issuer, audience, subject and UID consistency and returns only the issuer, UID and email-verification boolean.
- The route reports `platform_authorization: not_performed`. It does not create a Vibe Africa account, link to PostgreSQL, issue a first-party session, grant a role or authorize any creator/audience action.
- Firebase authentication is disabled by default. Enabling it requires `VIBE_FIREBASE_AUTH_ENABLED=true`, `VIBE_FIREBASE_PROJECT_ID` and server-side Application Default Credentials.

The automated tests use an injected verifier and an SDK test double to exercise HTTP failure behaviour and claim validation. They do not prove that a live Firebase project, service identity, signed token or real revocation query has been configured successfully. Live Firebase validation remains a required proof-of-concept gate.

## App Check

App Check should be evaluated for Android with Play Integrity and for the web client with the appropriate supported attestation provider. The client sends an App Check token separately from the user ID token, and FastAPI verifies it with the Admin SDK.

Roll out in monitor/report mode first, test real debug and release builds, then enforce on selected endpoints after legitimate app traffic is verified. App Check complements normal authentication, authorization, rate limiting and abuse detection; it does not replace them.

The current Android Play Integrity guidance notes that the default `PLAY_RECOGNIZED` label is not available to apps that are not published on Google Play. The build and distribution strategy therefore needs to be settled before strict App Check enforcement. Test the chosen configuration on the Samsung Galaxy A04e.

## Ghana and phone authentication

Firebase Authentication's phone-authentication documentation lists Ghana among regions expected to have good delivery rates, but it also warns that SMS delivery is not guaranteed and can vary by network. Treat this as a green light for a controlled carrier test, not proof of delivery on every Ghanaian mobile network.

Phone verification SMS is billed per message sent and requires a billing account. Google's published Identity Platform price table currently lists Ghana at USD 0.23 per SMS, with the first ten SMS per day not billed under that pricing model. Confirm the exact billing product, rates and quotas in the project's console before enabling production traffic. Standard Firebase Authentication currently documents a 3,000 verification-SMS-per-day limit, a per-IP hourly limit and a per-phone-number limit; these are abuse controls, not a cost ceiling.

Recommendation for an affordable first release:
- Start with email/password and/or Google sign-in where that meets the user need.
- Make verified phone number optional initially, unless a product or security requirement justifies it.
- Before enabling Ghana OTP, test delivery with consenting testers on the major local networks, set an SMS region allowlist, add application rate limits and alerts, and verify account-recovery behaviour.
- Use Firebase's fictional/test phone numbers for automated tests; never send test OTP messages to real numbers in CI.
- Never make an SMS verification code the only account-recovery route.

## Data and media boundaries

### PostgreSQL remains authoritative

Use PostgreSQL for accounts, authentication-identity mappings, private contact records, creator workspaces, memberships, permission grants, creator profiles, catalogue metadata, rights grants, review decisions, audience follows/library, entitlements, payments, immutable ledger entries, statements and payout records.

Firestore has a usage-based cost model for document reads, writes, deletes, stored data, indexes and egress. Its default database location is fixed after provisioning. The listed African Firestore region is Johannesburg (`africa-south1`). Do not create a Firestore database just because Firebase makes it easy; select a bounded need and region before provisioning.

### Media storage

Do not store media binaries in PostgreSQL or make an uploaded file public by default. When storage is approved, use a private bucket and a server-authorized resumable upload flow. FastAPI creates a short-lived, narrowly scoped upload authorization after checking creator workspace permission and declared asset metadata. New uploads enter a quarantine prefix/bucket and cannot be played or publicly delivered until validation, malware checks, rights review, processing and publication gates pass.

Current Cloud Storage for Firebase requirements state that Firebase projects must use the pay-as-you-go Blaze plan to provision or maintain Cloud Storage buckets; this requirement took effect on 3 February 2026. A no-cost usage allowance may still apply within Blaze, but the billing account is exposed to usage charges. Do not turn on Firebase Storage or attach billing without the owner's explicit budget and project review. A Google Cloud Storage bucket outside the Firebase Storage product still requires a proper Google Cloud billing, IAM and cost-control decision.

## Cost and abuse controls

Before any Firebase service is enabled for real users:
- Record the owner of the Google Cloud/Firebase project and confirm billing ownership.
- Enable billing budgets and alerts at multiple thresholds. Treat alerts as notifications, not hard spending caps.
- Restrict API keys by application and API where supported; never embed server credentials in clients.
- Set authentication SMS region policy and rate limits; monitor sent, delivered and verified OTP ratios.
- Enable App Check gradually and inspect invalid/unknown client traffic before enforcement.
- Define retention, access, export/deletion and incident-response controls for user data and diagnostics.
- Review service-specific quotas, pricing, data location and egress costs before provisioning.
- Keep non-production and production Firebase projects separate.

## Implementation gates

No Firebase integration is considered implemented until:
1. The project owner, project ID, environment separation and billing configuration are verified.
2. Authentication methods and recovery paths are selected after a Ghana-focused test.
3. FastAPI validates ID tokens and maps the issuer/subject to local PostgreSQL identities.
4. Positive and negative tests cover expired, malformed, wrong-project, revoked and disabled-user tokens.
5. App Check is evaluated independently and does not bypass user authorization.
6. FCM tokens and preferences have a secure lifecycle, and notification content contains no sensitive secrets.
7. API, security and Android device tests pass on the exact candidate commit.
8. Cost alerts, quota policies, secret management and rollback steps are documented.

## Deferred decisions

- Whether Firebase Authentication is the final provider or only the first integration candidate.
- Whether Identity Platform features (such as MFA, blocking functions or enhanced audit) justify the additional product and pricing review.
- Which federated sign-in methods and recovery policy to support.
- Hosting location for FastAPI and PostgreSQL.
- Media bucket provider, region, lifecycle policy and CDN.
- Whether any bounded realtime capability justifies Firestore.
- Telemetry consent, data retention and privacy configuration.
