# Security policy

Vibe Africa is a private project and is not currently a production service. Do not submit real user data, credentials, tokens, payment information or copyrighted media to this repository.

## Reporting

Report suspected vulnerabilities privately to the repository owner through an approved private contact channel. Do not publish exploit details or customer data in public issues.

## Baseline requirements

- Keep secrets in managed secret storage; never commit `.env` files, tokens, private keys or credentials.
- Require authentication and server-side authorization for every private or creator-only operation.
- Enforce content ownership and licensing rights on the server, not only in the client.
- Validate uploads by content, size, ownership, malware scanning and processing status before publication.
- Use short-lived access tokens, protected refresh-token rotation and session revocation.
- Rate-limit authentication, uploads, search and payment-related endpoints.
- Keep audit trails for moderation, rights changes, payouts and administrative access.
- Encrypt network traffic and sensitive stored data; redact secrets and personal data from logs.
- Run dependency and secret scanning in CI before production deployment.

A security review and incident-response procedure must be completed before public launch.
