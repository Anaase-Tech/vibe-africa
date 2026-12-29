# Production-readiness gates

A public launch is blocked until every applicable gate below has an owner, evidence and explicit sign-off.

## Product and rights

- Catalogue rights, territories, terms, usage scope and supporting agreements are recorded and enforced.
- Takedown, dispute, appeals, age/access controls and moderation operations are staffed and tested.
- Creator terms, audience terms, privacy notice and content rules are reviewed for operating territories.

## Security and privacy

- Threat model and data inventory are complete.
- Authentication, recovery, role and ownership checks pass negative tests.
- Secrets, encryption, rate limits, abuse controls and security scanning are active.
- Privacy and retention/deletion requests are tested.
- Independent security review and remediation are complete.

## Reliability and operations

- PostgreSQL migrations, backups and restore exercises are verified.
- Media processing retries, quarantine, dead-letter handling and recovery are tested.
- Monitoring, alerting, logs, traces, runbooks and incident-response exercise are complete.
- Load, latency, storage cost and CDN behaviour are measured against defined targets.

## Payments and creator accounting

- Provider, fees, settlement, territories and compliance requirements are verified.
- Webhook signatures, idempotency, duplicate handling, refunds and reconciliation are tested.
- Revenue rules are versioned and contractually documented.
- Statements, disputes, payout holds and creator support are verified.

## Device and accessibility

- Real builds are installed and tested on the Samsung Galaxy A04e and a representative device matrix.
- Low-memory, poor-network, interrupted upload/playback and app-upgrade paths are tested.
- Accessibility, localisation and age-appropriate behaviour are reviewed.

## Release evidence

- Required CI checks pass on the exact release commit.
- No open critical/high security findings remain without an approved risk decision.
- Deployment, rollback, data migration and recovery plans are rehearsed.
- The production URL, hosting account, environment, monitoring and ownership are verified—not assumed.
