#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -f .env ]]; then echo 'Create a private .env as described in README.md.' >&2; exit 1; fi
source .env
.venv/bin/python scripts/provision_oracle.py
.venv/bin/python manage.py migrate --noinput
.venv/bin/python scripts/grant_audit.py
.venv/bin/python scripts/create_demo_users.py
