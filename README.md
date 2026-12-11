# Synthetic PII access POC

**Local demonstration only. Do not use real employee data, Aadhaar, or production credentials. This is not a production system or a compliance assessment.**

Django/DRF uses Oracle XE with a masked directory, session authentication, organizational-unit scope, and a reason-required HR reveal. A small Next.js interface provides login, list, detail, reveal and hide. `PII_ADMIN` owns the synthetic source table; restricted database users see a masked view. The Django application uses `APP_RUNTIME` for ordinary database access and a separate `PII_ADMIN` connection for reveal. SQLite remains available solely for the original fast unit tests.

## Requirements and setup

Oracle XE 21c must already be running locally at `127.0.0.1:1521/XEPDB1` with the six named POC accounts provisioned. Python, Node.js and npm are required. The scripts change only POC-specific schema objects and grants, but Oracle DDL commits implicitly; use a dedicated synthetic environment.

```sh
uv venv .venv
uv pip install --python .venv/bin/python -r requirements.txt
npm ci --prefix frontend
```

Create a private `.env` in the project root with mode 600. Set `POC_ORACLE=1`, `ORACLE_DSN=127.0.0.1:1521/XEPDB1`, `APP_RUNTIME_PASSWORD`, `PII_ADMIN_PASSWORD`, `DBA_ADMIN_PASSWORD`, `DEV_READONLY_PASSWORD`, `PROD_SUPPORT_READONLY_PASSWORD`, `AUDIT_READONLY_PASSWORD`, and a separate `DEMO_PASSWORD` for the demo web accounts. Each line must be a shell `export NAME=value`; quote values safely for your shell. The `.env` file is ignored by Git. Do not paste it into logs, tickets, or commits. Password values are intentionally omitted here.

Run setup once, then build the UI:

```sh
scripts/setup.sh
npm run build --prefix frontend
```

Setup creates synthetic employees if absent and creates `hr-demo`, `viewer-demo`, and `remote-hr-demo` with the configured `DEMO_PASSWORD` only if those users do not already exist. It does not reset existing passwords or overwrite existing records. The HR and viewer users belong to unit A; the remote HR user belongs to unit B. The `.env` created for this local workspace already contains a randomly generated demo password; read it privately from that ignored file.

Start the services in separate terminals:

```sh
scripts/run_backend.sh
scripts/run_frontend.sh
```

Open `http://127.0.0.1:3187`. Both scripts bind only to loopback; Django listens on port 8000. Stop them with Ctrl-C. If a port is occupied, resolve the conflict before running; do not enter credentials into an unverified site. Next.js proxies `/api/` to Django on loopback. No CRUD endpoints are enabled.

## Validation

```sh
# Run original isolated unit tests using SQLite
.venv/bin/python manage.py test employees
# Run checks against the existing Oracle POC, without dropping test schemas
source .env
.venv/bin/python scripts/check_oracle.py
.venv/bin/python scripts/check_api_oracle.py
# With both local servers running, and Chrome at /usr/bin/google-chrome:
node frontend/browser-check.cjs
```

The database check connects separately as all six accounts, checks restricted access to the source, masked view and audit table, and checks predicates against masked values. The API check exercises authentication, scope, reason and role denials, successful reveal, audit write failure, reveal failure, and CSRF. The browser check performs the HR flow. These scripts create audit events; do not use them against a non-POC database.

## Security boundary and limitations

- Masked view names are synthetic labels; the view exposes a surrogate ID, synthetic unit, and partial identifiers/contact values. Raw email, phone, and employee number are not available as view columns. These partial values can themselves be filtered and correlated, so they are not a general inference-proof solution.
- Application authorization, organizational scope and audit are enforced in Django, not by Oracle row-level policy. The application has the `PII_ADMIN` credential for direct source access, so compromise of the Django process or that credential bypasses the application checks. There is no database-enforced reveal procedure, independent audit authority, reauthentication, rate limiting, or tamper resistance. The app-owned audit table and demo users are mutable by the application account.
- A successful reveal audit is committed before the source is queried and the response sent; a subsequent query failure adds a failure event when possible. Denial audit is best-effort when audit storage itself fails. Anonymous, CSRF-rejected, and unknown-target attempts cannot be recorded in the existing actor/employee audit model. Never put sensitive values in the free-text reason.
- Browser hide only removes the displayed values; it cannot undo disclosure, screenshots, or copying. Data can remain in browser/process memory. Session cookies, development settings, and the shared demo password are suitable only for loopback testing.
- The application account has schema creation privileges for Django migrations and owns Django tables. The read-only database accounts are not Django logins. Audit access exposes application audit records to `AUDIT_READONLY`. Grants and account credentials are local POC configuration, not a production role design.
- Oracle XE 21c does **not** validate Oracle 19c Enterprise Edition Advanced Security Option, Data Redaction, or TDE. No encryption, recovery, licensing, legal, DPDP, or production-readiness claim follows from this POC.

The earlier [concept brief](docs/concept-brief.md) and [delivery plan](docs/delivery-plan.md) describe open decisions and production-stage work.
