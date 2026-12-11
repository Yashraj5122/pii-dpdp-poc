from django.core.management.base import BaseCommand

from employees.models import Employee


class Command(BaseCommand):
    help = "Create or refresh a small, deterministic set of synthetic employees."

    def handle(self, *args, **options):
        sample = [
            ("SYN-1001", "Synthetic", "Employee", "synthetic.employee@example.test", "555-0101", "synthetic-unit-a"),
            ("SYN-1002", "Sample", "Colleague", "sample.colleague@example.test", "555-0102", "synthetic-unit-a"),
            ("SYN-2001", "Other", "Unit", "other.unit@example.test", "555-0201", "synthetic-unit-b"),
        ]
        for number, first, last, email, phone, unit in sample:
            Employee.objects.update_or_create(
                employee_number=number,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "email": email,
                    "phone": phone,
                    "organizational_unit": unit,
                },
            )
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(sample)} synthetic employees."))
