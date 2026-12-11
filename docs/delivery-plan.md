# Delivery plan — draft, not approved

## 0. Decisions and discovery
Obtain legal, privacy, DBA and owner sign-off on data handling, role/field/object matrix, Aadhaar, export, retention, break-glass and licensing. Inventory available environments and integration needs. Verify current applicable requirements with official sources and counsel. Exit: decision owners and approved policy/role matrix; unresolved blockers explicitly tracked.

## 1. Application MVP
Design API and database contract first. Build Django/DRF and Next.js with synthetic data, separate database ownership, masking driven by a versioned policy, scope checks, cookie/CSRF security, audit and controlled reveal. Decide local test database based on compatibility. Exit: automated positive/negative authorization, masking, reveal, audit, log-leak, rate-limit and session tests pass; no database-security claims from local tests.

## 2. Database control verification
With DBA and a confirmed entitled Oracle 19c environment, validate version-specific view/procedure grants, Redaction and inference protections, identifier lifecycle, unified audit and negative-account tests using python-oracledb. Compare implementation against policy behavior rather than assuming every mask can be generated identically. Exit: recorded results per account, including failure paths and raw predicate attacks; production-like release gate fails if required tests did not run.

## 3. Encryption and recovery
DBA validates TDE, keystore custody, restart and encrypted backup restore including wallet recovery. Exit: documented, evidenced restore and recovery drill.

## 4. Operations and break-glass
Define independent approval, short-lived elevation, automated revocation with monitored failure handling, audit/review and runbooks. Exit: recorded end-to-end drill, including expiration and failure escalation.

## 5. Production hardening and evidence
Assess container/dependency security, secrets, TLS, access reviews, CI/CD gates and organizational/legal obligations. Exit: security and legal review with verified evidence; no blanket compliance claim.

## Initial design work queue
1. Confirm decision owners and Phase 0 inputs.
2. Define threat model, trust boundaries and reveal-path enforcement, including application credential compromise and audit failure.
3. Write testable field/role/object policy with explicit data minimization; determine which fields need to leave Oracle for normal views.
4. Specify API error semantics, lifecycle of database session context, audit schema, failure behavior and cross-system correlation.
5. Define licensed test environment, entitlement checks, test data, CI gates and recovery evidence.
6. Review design independently and obtain approval before implementation.

## Acceptance evidence
Application tests cover denied and allowed access, cross-scope attempts, no-store, synthetic PII log scanning, audit write failures and session isolation. Database tests prove restricted sessions cannot access base data or infer sensitive values through exposed interfaces. Operations drills record restore and revocation outcomes. Document what was run, environment and limitations; not-run controls are not passes.

## Open issues and dependencies
All decisions in the concept brief are open. The source document's Oracle licensing, platform and Redaction statements must be checked against the actual Oracle edition, release and contract. Its statements about client identifiers, hash lookups and break-glass expiry are design proposals, not proven controls. No schedule or cost is committed.
