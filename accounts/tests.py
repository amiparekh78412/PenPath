
from django.test import TestCase, RequestFactory
from django.http import HttpResponse
from django.core.exceptions import PermissionDenied

from accounts.models import User
from accounts.permissions import admin_required, admin_or_tester_required


def sample_view(request):
    return HttpResponse("Access granted")


class RolePermissionTests(TestCase):

    def setUp(self):
        self.factory = RequestFactory()

        self.admin = User.objects.create_user(
            username="test_admin",
            password="TestPassword123!",
            role="ADMIN",
            is_superuser=True,
            is_staff=True,
        )

        self.tester = User.objects.create_user(
            username="test_tester",
            password="TestPassword123!",
            role="TESTER",
        )

        self.viewer = User.objects.create_user(
            username="test_viewer",
            password="TestPassword123!",
            role="VIEWER",
        )

    def make_request(self, user):
        request = self.factory.get("/")
        request.user = user
        return request

    def test_admin_can_access_admin_pages(self):
        protected_view = admin_required(sample_view)
        response = protected_view(self.make_request(self.admin))
        self.assertEqual(response.status_code, 200)

    def test_tester_cannot_access_admin_pages(self):
        protected_view = admin_required(sample_view)

        with self.assertRaises(PermissionDenied):
            protected_view(self.make_request(self.tester))

    def test_viewer_cannot_access_admin_pages(self):
        protected_view = admin_required(sample_view)

        with self.assertRaises(PermissionDenied):
            protected_view(self.make_request(self.viewer))

    def test_admin_and_tester_can_access_assessment_pages(self):
        protected_view = admin_or_tester_required(sample_view)

        for user in [self.admin, self.tester]:
            response = protected_view(self.make_request(user))
            self.assertEqual(response.status_code, 200)

    def test_viewer_cannot_access_assessment_management(self):
        protected_view = admin_or_tester_required(sample_view)

        with self.assertRaises(PermissionDenied):
            protected_view(self.make_request(self.viewer))
