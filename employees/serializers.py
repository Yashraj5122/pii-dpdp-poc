from rest_framework import serializers

from employees.models import Employee


class EmployeeMaskedSerializer(serializers.ModelSerializer):
    employee_number = serializers.SerializerMethodField()
    email = serializers.SerializerMethodField()
    phone = serializers.SerializerMethodField()

    class Meta:
        model = Employee
        fields = ("id", "employee_number", "first_name", "last_name", "email", "phone")

    def get_email(self, employee):
        local, domain = employee.email.split("@", 1)
        return f"{local[:1]}***@{domain}"

    def get_employee_number(self, employee):
        return f"***{employee.employee_number[-4:]}"

    def get_phone(self, employee):
        return f"***-**{employee.phone[-2:]}"
