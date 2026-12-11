# Concept brief — draft

## Problem and users
Employee PII requires controlled access across HR, application users, developers, support and auditors, while Oracle remains the source of truth. The provided review is the working brief; actual organizational requirements and legal applicability remain to be confirmed.

## Goals
Prove masked-by-default workflows, field- and object-level authorization, purpose-bound audited reveal, database least privilege, and independently verified database controls. Demonstrate controls with synthetic data and explicit evidence. A technical control does not establish DPDP compliance.

## Non-goals
Production deployment, actual employee data, a legal compliance certification, self-approved break-glass, and claiming Oracle Advanced Security controls were tested without an appropriate environment.

## Candidate architecture
Browser → HTTPS reverse proxy → Django/DRF authorization, masking and audit services → Oracle. Next.js never connects directly to Oracle. DBA-owned employee data and application-owned audit tables are separate. The design must prove ordinary queries do not retrieve original PII and that access to the database reveal path cannot be bypassed through the application account; proposed views/procedures and privilege boundaries require Oracle-specific validation.

## Alternatives to resolve
- Database interfaces: masked views plus narrowly scoped reveal procedures versus direct table grants; prefer least privilege but validate Redaction interaction and Oracle capabilities.
- Local database: Oracle XE/other compatible development instance versus mocks for isolated tests; neither substitutes for licensed 19c security testing.
- Sensitive identifiers: no full Aadhaar by default; token/last-four approach subject to legal decision. Keyed-hash lookup only if approved and genuinely needed; key custody, enumeration risks, rotation and access control require design.

## Constraints and risks
Oracle licensing, versions, deployment support and exact redaction capabilities are unverified assumptions, not established facts. Data Redaction alone does not prevent inference; restricted interfaces must not expose raw filterable values. Client identifiers must be set and cleared safely on pooled connections, including errors, and database audit attribution verified. Define fail-closed reveal/audit behavior, safe logging, reauthentication, rate limits, cookie/CSRF handling and concurrency before implementation. Browser hide/timeout cannot undo copying, screenshots or previously delivered data.

## Decisions required
Aadhaar legality and representation; employee-number classification/access; restricted exports; object-scope ownership; retention/deletion; break-glass approvers and access reviewers; named licensed Oracle test environment and entitlement; authentication provider and reauthentication; current applicable DPDP and UIDAI requirements; organization and deployment constraints. All remain open pending owner/legal/security/DBA input.
