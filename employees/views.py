from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework import status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from django.db import connection
from employees import oracle_repository
from employees.models import AuditEvent, Employee
from employees.serializers import EmployeeMaskedSerializer


class NoStoreAPIView(APIView):
    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        response["Cache-Control"] = "no-store"
        response["Pragma"] = "no-cache"
        return response


class EmployeeListView(NoStoreAPIView):
    def get(self, request):
        if connection.vendor == "oracle":
            return Response(oracle_repository.list_employees(request.user.organizational_unit))
        employees = Employee.objects.filter(organizational_unit=request.user.organizational_unit).order_by("id")
        return Response(EmployeeMaskedSerializer(employees, many=True).data)


class EmployeeDetailView(NoStoreAPIView):
    def get(self, request, employee_id):
        if connection.vendor == "oracle":
            employee = oracle_repository.get_employee(employee_id)
            if employee is None or employee["organizational_unit"] != request.user.organizational_unit:
                return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
            return Response(employee)
        employee = Employee.objects.filter(
            id=employee_id, organizational_unit=request.user.organizational_unit
        ).first()
        if employee is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(EmployeeMaskedSerializer(employee).data)


class EmployeeRevealView(NoStoreAPIView):
    def post(self, request, employee_id):
        is_oracle = connection.vendor == "oracle"
        employee = oracle_repository.get_employee(employee_id) if is_oracle else Employee.objects.filter(id=employee_id).first()
        if employee is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        submitted_reason = request.data.get("reason", "")
        reason = submitted_reason.strip()[:500] if isinstance(submitted_reason, str) else ""

        unit = employee["organizational_unit"] if is_oracle else employee.organizational_unit
        if unit != request.user.organizational_unit:
            self._audit_denial(request.user, employee_id, reason, "out_of_scope")
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        if request.user.role != "HR":
            self._audit_denial(request.user, employee_id, reason, "role_denied")
            return Response({"detail": "HR role required."}, status=status.HTTP_403_FORBIDDEN)
        if not reason:
            self._audit_denial(request.user, employee_id, "", "reason_required")
            raise ValidationError({"reason": "A nonblank reason is required."})

        try:
            event = AuditEvent.objects.create(
                actor=request.user, employee_id=employee_id, action="reveal", reason=reason, outcome="allowed"
            )
        except Exception as exc:
            raise APIException("Reveal unavailable because the audit record could not be saved.") from exc

        try:
            values = oracle_repository.reveal(employee_id) if is_oracle else {"email": employee.email, "phone": employee.phone}
        except Exception:
            self._audit_denial(request.user, employee_id, "", "reveal_failed")
            return Response({"detail": "Reveal unavailable."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        return Response({"id": employee_id, **values, "audit_id": event.id})

    @staticmethod
    def _audit_denial(actor, employee_id, reason, outcome):
        try:
            AuditEvent.objects.create(
                actor=actor, employee_id=employee_id, action="reveal", reason=reason, outcome=f"denied:{outcome}"
            )
        except Exception:
            # Denial must remain a denial if audit storage is unavailable.
            pass


@method_decorator(csrf_protect, name="dispatch")
class SessionLoginView(NoStoreAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        user = authenticate(request, username=request.data.get("username"), password=request.data.get("password"))
        if user is None:
            return Response({"detail": "Invalid credentials."}, status=status.HTTP_400_BAD_REQUEST)
        login(request, user)
        return Response({"id": user.id, "username": user.username})


class SessionLogoutView(NoStoreAPIView):
    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


def csrf_cookie(request):
    from django.middleware.csrf import get_token

    response = JsonResponse({"csrfToken": get_token(request)})
    response["Cache-Control"] = "no-store"
    return response
