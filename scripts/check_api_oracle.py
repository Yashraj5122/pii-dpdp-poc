"""Exercise the real Oracle-backed API without creating or dropping test schemas."""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()
from django.test import Client
from unittest.mock import patch
from employees.models import AuditEvent

password = os.environ['DEMO_PASSWORD']
def login(username):
    c = Client(enforce_csrf_checks=True, raise_request_exception=False)
    c.get('/api/csrf/')
    token = c.cookies['csrftoken'].value
    r = c.post('/api/session/login/', {'username': username, 'password': password}, content_type='application/json', HTTP_X_CSRFTOKEN=token)
    assert r.status_code == 200, 'login failed'
    c.get('/api/csrf/')
    return c, c.cookies['csrftoken'].value

def reveal(c, token, ident, reason):
    return c.post(f'/api/employees/{ident}/reveal/', {'reason': reason}, content_type='application/json', HTTP_X_CSRFTOKEN=token)

assert Client().get('/api/employees/').status_code == 403
hr, csrf = login('hr-demo')
r = hr.get('/api/employees/')
assert r.status_code == 200 and len(r.json()) == 2 and r['Cache-Control'] == 'no-store'
assert all('***' in row['email'] for row in r.json())
assert hr.get('/api/employees/3/').status_code == 404
before = AuditEvent.objects.count()
r = reveal(hr, csrf, 1, 'Synthetic payroll test')
assert r.status_code == 200 and r.json()['email'].endswith('@example.test')
assert AuditEvent.objects.filter(id=r.json()['audit_id'], outcome='allowed').exists()
assert reveal(hr, csrf, 1, ' ').status_code == 400
viewer, vcsrf = login('viewer-demo')
assert reveal(viewer, vcsrf, 1, 'Synthetic test').status_code == 403
remote, rcsrf = login('remote-hr-demo')
assert reveal(remote, rcsrf, 1, 'Synthetic test').status_code == 404
assert AuditEvent.objects.count() >= before + 4
with patch('employees.views.AuditEvent.objects.create', side_effect=RuntimeError('unavailable')):
    r = reveal(hr, csrf, 1, 'Synthetic test')
    assert r.status_code == 500 and b'example.test' not in r.content
with patch('employees.oracle_repository.reveal', side_effect=RuntimeError('unavailable')):
    r = reveal(hr, csrf, 1, 'Synthetic test')
    assert r.status_code == 503 and b'example.test' not in r.content
    assert AuditEvent.objects.filter(outcome='denied:reveal_failed').exists()
assert hr.post('/api/employees/1/reveal/', {'reason':'test'}, content_type='application/json').status_code == 403
print('Oracle API authentication, scope, masking, audit, CSRF and failure checks passed.')
