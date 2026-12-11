# Local Django Slice Implementation Plan

> **For agentic workers:** Use native in-session execution. Steps use checkbox syntax.

**Goal:** Build and verify a local-only Django/DRF employee data slice with synthetic data, scoped masked reads, and audited HR reveal.

**Architecture:** A Django app owns synthetic employee and audit records in local SQLite. Django session authentication and CSRF protect DRF endpoints; queryset scoping limits reads to the caller's organizational unit, while HR reveal requires an explicit reason and an audit row written before sensitive fields are returned.

**Tech Stack:** Python, Django, Django REST Framework, SQLite, Django test client.

**Spec:** `README.md`, `docs/concept-brief.md`, `docs/delivery-plan.md`, and the user's local-only scope.

## Global Constraints

- Development and tests use synthetic data only; no real PII, Aadhaar, Oracle, or credentials.
- Do not make DPDP compliance, Oracle, or production security claims.
- Keep all changes within this repository; do not commit or push.
- Verify positive and negative authentication, scope, reveal, caching, and audit behavior.

## Review Focus

- Unauthenticated requests must fail and session-authenticated unsafe requests must require CSRF; test anonymous API and missing-CSRF reveal.
- Employees outside the caller's unit must not be listed or retrievable; test cross-unit detail denial.
- Reveal needs HR role, object scope, and a nonblank reason; test each denied path and that denial is audited when possible.
- Revealed and masked responses must use no-store headers; test both response classes.
- Audit persistence failure must prevent reveal; test with a failing audit insert.

---

### Task 1: Project setup and read authorization

**Files:**
- Create: `requirements.txt`, `manage.py`, `config/settings.py`, `config/urls.py`, `employees/models.py`, `employees/serializers.py`, `employees/views.py`, `employees/urls.py`, `employees/tests/test_employee_api.py`
- Modify: `README.md`

**Interfaces:**
- API: `GET /api/employees/` returns scoped, masked records; `GET /api/employees/<id>/` returns one scoped, masked record.
- Session login uses Django's built-in session endpoints; tests create authenticated users with role and organizational unit.

- [x] Write tests for unauthenticated denial, scoped list/detail, masked fields, and no-store headers.
- [x] Run the tests and confirm they fail because the project/API is absent.
- [x] Add minimal Django/DRF project, models, API and SQLite settings to satisfy tests.
- [x] Run focused tests and then the full suite.

### Task 2: Reason-required audited reveal

**Files:**
- Modify: `employees/views.py`, `employees/urls.py`
- Test: `employees/tests/test_employee_api.py`

**Interfaces:**
- `POST /api/employees/<id>/reveal/` accepts `{ "reason": "..." }` and returns the minimum synthetic sensitive fields only for in-scope HR users.
- `AuditEvent` records actor, target, action, reason, outcome, and timestamp; audit failure blocks successful reveal.

- [x] Add failing tests for allowed reveal, non-HR denial, out-of-scope denial, missing/blank reason, denied-attempt audit, and audit-write failure.
- [x] Run focused tests and verify expected failures.
- [x] Implement authorization, denial audit where feasible, and fail-closed successful reveal audit.
- [x] Run focused tests and then the full suite.

### Task 3: Synthetic seed, docs, and final verification

**Files:**
- Create: `employees/management/commands/seed_synthetic.py`, migrations
- Modify: `README.md`

- [x] Document install, migration, synthetic seed, run, tests, endpoint behavior, and limitations.
- [x] Generate migrations and add a deterministic synthetic-only seed command.
- [x] Run migrations, seed locally, and run the full test suite.
- [x] Report exact command outcomes and remaining limitations; do not commit or push.
