# Initial threat model

| Threat | Impact | Minimum control before affected feature ships |
|---|---|---|
| Account takeover | Account, content and financial loss | MFA/step-up where suitable, secure recovery, rate limits, session rotation/revocation and alerts |
| Creator impersonation | Fraudulent uploads and earnings diversion | Identity/ownership verification, verified payout destination, change cooling-off and audit trail |
| Unlicensed upload | Copyright and contractual exposure | Rights evidence, human review, territory/term grants, takedown and dispute workflow |
| Unauthorized media access | Leakage and rights violations | Private origin, signed short-lived delivery, entitlement and territory checks |
| Malicious media file | Worker compromise or user harm | Quarantine, file-type/content validation, malware scanning, sandboxed processing and resource limits |
| Fake engagement | Misleading discovery and payouts | Server-side event validation, abuse detection, audit and dispute process |
| Payment replay or forged webhook | Duplicate access or financial loss | Signature verification, idempotency, immutable events and reconciliation |
| Privileged insider misuse | Data, rights or payout abuse | Least privilege, dual control for sensitive finance/rights actions, immutable audit logs and reviews |
| Data exposure | Privacy and legal risk | Data minimisation, encryption, access control, retention/deletion and incident response |
| Service outage or data loss | Loss of access and business continuity | Monitoring, tested backups, restore exercises, rate/queue protection and recovery runbooks |

This is an initial threat inventory, not a completed penetration test or security certification.
