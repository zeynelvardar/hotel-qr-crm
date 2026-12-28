"""Admin custom_admin_index redirect tests."""

from django.test import TestCase, RequestFactory
from django.contrib.auth.models import AnonymousUser

from accounts.factories import HotelFactory, StaffFactory
from accounts.admin import custom_admin_index


class AdminIndexRedirectTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.hotel = HotelFactory.create()

    def test_non_superuser_redirected_to_cockpit(self):
        staff = StaffFactory.guest_relations(hotel=self.hotel)
        request = self.factory.get("/admin/")
        request.user = staff
        response = custom_admin_index(request)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/chats/staff/cockpit/", response.url)

    def test_admin_role_redirected_to_cockpit(self):
        admin = StaffFactory.admin(hotel=self.hotel)
        request = self.factory.get("/admin/")
        request.user = admin
        response = custom_admin_index(request)
        self.assertEqual(response.status_code, 302)

    def test_superadmin_not_redirected(self):
        superadmin = StaffFactory.superadmin()
        request = self.factory.get("/admin/")
        request.user = superadmin
        # Should call original_admin_index -> returns TemplateResponse or similar
        response = custom_admin_index(request)
        # Not a redirect to cockpit
        if hasattr(response, "status_code"):
            self.assertNotEqual(response.status_code, 302)
