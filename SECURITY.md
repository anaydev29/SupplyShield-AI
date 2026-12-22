# Security Policy

## Supported Versions

SupplyShield AI is currently in pre-release development (`v0.1.0`). Security fixes target the `main` branch.

| Version | Supported |
| :--- | :---: |
| `main` (v0.1.x dev) | Yes |

## Implemented Controls (`v0.1.0` Stage 4)
- **Password hashing:** Argon2id (`argon2-cffi`) with baseline strength validation.
- **Tokens:** Signed JWT access/refresh tokens (`PyJWT`) with strict `type` enforcement and claim checks.
- **RBAC & tenant isolation:** Role guards (`require_roles`) plus mandatory `assert_same_organization` checks across org/user endpoints.
- **Audit trail:** Append-only `audit_logs` entries for registration, login, failed login, password changes, user creation, role updates, and status updates.

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

1. Use **GitHub Security Advisories** ("Report a vulnerability" under the repository's **Security** tab), OR contact the repository maintainer privately via the email listed on their GitHub profile.
2. Include:
   - Affected module/endpoint/file
   - Steps to reproduce or proof-of-concept
   - Potential impact (e.g., cross-tenant data leakage, auth bypass, secret exposure, unapproved rescue execution)
   - Suggested remediation, if known

## Security Baseline Expectations

When contributing to SupplyShield AI, always preserve:
- **Organization-level data isolation:** Every tenant-scoped query must filter by `organization_id`.
- **No secrets in git:** Use `.env` (gitignored) and environment variables only.
- **Human approval integrity:** Rescue dispatch endpoints must verify a valid, authorized `approvals` record.
- **Input validation:** Validate all API, MQTT, and webhook payloads with Pydantic schemas.
- **Safe LLM boundaries:** Do not send private partner data or PII to free-tier cloud LLM APIs that may train on inputs.
