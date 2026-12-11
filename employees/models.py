from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [("HR", "HR"), ("VIEWER", "Viewer")]
    role = models.CharField(max_length=12, choices=ROLE_CHOICES, default="VIEWER")
    organizational_unit = models.CharField(max_length=80)


class Employee(models.Model):
    employee_number = models.CharField(max_length=24, unique=True)
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    email = models.EmailField()
    phone = models.CharField(max_length=24)
    organizational_unit = models.CharField(max_length=80, db_index=True)

    def __str__(self):
        return f"{self.employee_number} (synthetic)"


class AuditEvent(models.Model):
    actor = models.ForeignKey(User, on_delete=models.PROTECT, related_name="audit_events")
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="audit_events", db_constraint=False)
    action = models.CharField(max_length=40)
    reason = models.CharField(max_length=500, blank=True)
    outcome = models.CharField(max_length=32)
    created_at = models.DateTimeField(auto_now_add=True)
