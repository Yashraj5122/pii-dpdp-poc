import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()
from employees.models import User
for username, role, unit in [('hr-demo','HR','synthetic-unit-a'), ('viewer-demo','VIEWER','synthetic-unit-a'), ('remote-hr-demo','HR','synthetic-unit-b')]:
    user, created = User.objects.get_or_create(username=username, defaults={'role': role, 'organizational_unit': unit})
    if created:
        user.set_password(os.environ['DEMO_PASSWORD'])
        user.save()
print('Demo users exist; existing users were not modified.')
