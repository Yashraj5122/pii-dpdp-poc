from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from unittest.mock import patch

from employees.models import AuditEvent, Employee


class EmployeeReadApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.unit = "synthetic-unit-a"
        self.user = get_user_model().objects.create_user(
            username="viewer", password="local-test-password", organizational_unit=self.unit
        )
        self.employee = Employee.objects.create(
            employee_number="SYN-1001",
            first_name="Synthetic",
            last_name="Employee",
            email="synthetic.employee@example.test",
            phone="555-0101",
            organizational_unit=self.unit,
        )
        self.other_employee = Employee.objects.create(
            employee_number="SYN-2001",
            first_name="Other",
            last_name="Unit",
            email="other.unit@example.test",
            phone="555-0201",
            organizational_unit="synthetic-unit-b",
        )

    def test_employee_list_is_authenticated_scoped_masked_and_no_store(self):
        anonymous = self.client.get(reverse("employee-list"))
        self.assertEqual(anonymous.status_code, 403)

        self.client.force_authenticate(self.user)
        response = self.client.get(reverse("employee-list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["id"] for item in response.data], [self.employee.id])
        self.assertEqual(response.data[0]["employee_number"], "***1001")
        self.assertEqual(response.data[0]["email"], "s***@example.test")
        self.assertEqual(response.data[0]["phone"], "***-**01")
        self.assertNotIn("email", response.data[0].get("raw", {}))
        self.assertEqual(response["Cache-Control"], "no-store")

    def test_employee_detail_hides_out_of_scope_object(self):
        self.client.force_authenticate(self.user)

        response = self.client.get(reverse("employee-detail", args=[self.other_employee.id]))

        self.assertEqual(response.status_code, 404)

    def test_employee_detail_masks_contact_and_employee_number(self):
        self.client.force_authenticate(self.user)

        response = self.client.get(reverse("employee-detail", args=[self.employee.id]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["employee_number"], "***1001")
        self.assertEqual(response.data["email"], "s***@example.test")
        self.assertEqual(response.data["phone"], "***-**01")

    def test_session_login_creates_authenticated_session(self):
        client = APIClient(enforce_csrf_checks=True)
        client.get(reverse("csrf-cookie"))
        csrf = client.cookies["csrftoken"].value

        login_response = client.post(
            reverse("session-login"),
            {"username": "viewer", "password": "local-test-password"},
            format="json",
            HTTP_X_CSRFTOKEN=csrf,
        )
        response = client.get(reverse("employee-list"))

        self.assertEqual(login_response.status_code, 200)
        self.assertEqual(response.status_code, 200)

    def test_session_login_allows_local_frontend_origin_only(self):
        client = APIClient(enforce_csrf_checks=True)
        client.get(reverse("csrf-cookie"))
        csrf = client.cookies["csrftoken"].value
        payload = {"username": "viewer", "password": "local-test-password"}

        allowed = client.post(
            reverse("session-login"), payload, format="json",
            HTTP_X_CSRFTOKEN=csrf, HTTP_ORIGIN="http://127.0.0.1:3187",
        )
        self.assertEqual(allowed.status_code, 200)

        client.logout()
        client.get(reverse("csrf-cookie"))
        csrf = client.cookies["csrftoken"].value
        rejected = client.post(
            reverse("session-login"), payload, format="json",
            HTTP_X_CSRFTOKEN=csrf, HTTP_ORIGIN="http://evil.example",
        )
        self.assertEqual(rejected.status_code, 403)

    def test_session_login_rejects_missing_csrf_token(self):
        client = APIClient(enforce_csrf_checks=True)

        response = client.post(
            reverse("session-login"),
            {"username": "viewer", "password": "local-test-password"},
            format="json",
        )

        self.assertEqual(response.status_code, 403)


class EmployeeRevealApiTests(TestCase):
    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)
        self.employee = Employee.objects.create(
            employee_number="SYN-3001",
            first_name="Reveal",
            last_name="Target",
            email="reveal.target@example.test",
            phone="555-0301",
            organizational_unit="synthetic-unit-a",
        )
        self.hr_user = get_user_model().objects.create_user(
            username="hr", password="local-test-password", role="HR", organizational_unit="synthetic-unit-a"
        )
        self.viewer = get_user_model().objects.create_user(
            username="viewer", password="local-test-password", organizational_unit="synthetic-unit-a"
        )

    def authenticate_with_csrf(self, user):
        self.client.force_login(user)
        self.client.get(reverse("csrf-cookie"))
        return self.client.cookies["csrftoken"].value

    def test_hr_reveal_requires_reason_and_audits_before_returning_sensitive_data(self):
        csrf = self.authenticate_with_csrf(self.hr_user)

        response = self.client.post(
            reverse("employee-reveal", args=[self.employee.id]),
            {"reason": "Resolve synthetic payroll test"},
            format="json",
            HTTP_X_CSRFTOKEN=csrf,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["email"], "reveal.target@example.test")
        self.assertEqual(response["Cache-Control"], "no-store")
        self.assertTrue(response.data["audit_id"])

    def test_non_hr_reveal_is_denied_and_audited(self):
        csrf = self.authenticate_with_csrf(self.viewer)

        response = self.client.post(
            reverse("employee-reveal", args=[self.employee.id]),
            {"reason": "Synthetic test"},
            format="json",
            HTTP_X_CSRFTOKEN=csrf,
        )

        self.assertEqual(response.status_code, 403)
        event = self.employee.audit_events.get(outcome="denied:role_denied")
        self.assertLessEqual(len(event.outcome), event._meta.get_field("outcome").max_length)

    def test_blank_reason_is_denied_and_audited(self):
        csrf = self.authenticate_with_csrf(self.hr_user)

        response = self.client.post(
            reverse("employee-reveal", args=[self.employee.id]),
            {"reason": "  "},
            format="json",
            HTTP_X_CSRFTOKEN=csrf,
        )

        self.assertEqual(response.status_code, 400)
        self.assertTrue(self.employee.audit_events.filter(outcome__startswith="denied:").exists())

    def test_out_of_scope_reveal_is_denied_and_audited(self):
        remote_hr = get_user_model().objects.create_user(
            username="remote_hr", password="local-test-password", role="HR", organizational_unit="synthetic-unit-b"
        )
        csrf = self.authenticate_with_csrf(remote_hr)

        response = self.client.post(
            reverse("employee-reveal", args=[self.employee.id]),
            {"reason": "Synthetic test"},
            format="json",
            HTTP_X_CSRFTOKEN=csrf,
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(self.employee.audit_events.filter(outcome__startswith="denied:").exists())

    def test_out_of_scope_reveal_with_blank_reason_does_not_disclose_object_existence(self):
        remote_hr = get_user_model().objects.create_user(
            username="remote_hr_blank", password="local-test-password", role="HR", organizational_unit="synthetic-unit-b"
        )
        csrf = self.authenticate_with_csrf(remote_hr)

        response = self.client.post(
            reverse("employee-reveal", args=[self.employee.id]),
            {"reason": " "},
            format="json",
            HTTP_X_CSRFTOKEN=csrf,
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(self.employee.audit_events.filter(outcome="denied:out_of_scope").exists())

    def test_missing_csrf_token_blocks_reveal(self):
        self.client.force_login(self.hr_user)

        response = self.client.post(
            reverse("employee-reveal", args=[self.employee.id]),
            {"reason": "Synthetic test"},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_audit_write_failure_fails_closed_without_revealing_data(self):
        csrf = self.authenticate_with_csrf(self.hr_user)

        with patch.object(AuditEvent.objects, "create", side_effect=RuntimeError("audit storage unavailable")):
            response = self.client.post(
                reverse("employee-reveal", args=[self.employee.id]),
                {"reason": "Synthetic test"},
                format="json",
                HTTP_X_CSRFTOKEN=csrf,
            )

        self.assertEqual(response.status_code, 500)
        self.assertNotIn("email", response.data)
