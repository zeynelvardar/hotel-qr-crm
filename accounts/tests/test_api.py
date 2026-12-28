"""StaffManagementViewSet API tests."""

from django.urls import reverse
from rest_framework.test import APIClient

from accounts.factories import HotelFactory, StaffFactory
from accounts.models import Staff


class StaffManagementApiTests(TestCase := __import__("django.test", fromlist=["TestCase"]).TestCase):
    def setUp(self):
        self.client = APIClient()
        self.hotel = HotelFactory.create()
        self.admin = StaffFactory.admin(hotel=self.hotel)
        self.gr = StaffFactory.guest_relations(hotel=self.hotel)
        self.other_hotel = HotelFactory.create()
        self.other_admin = StaffFactory.admin(hotel=self.other_hotel)

    def test_unauthenticated_returns_401_or_403(self):
        url = reverse("staff-management-list")
        resp = self.client.get(url)
        self.assertIn(resp.status_code, [401, 403])

    def test_admin_sees_only_own_hotel_staff(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("staff-management-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        # other_hotel staff must not appear
        emails = [s["email"] for s in resp.data["results"]] if "results" in resp.data else [s["email"] for s in resp.data]
        self.assertNotIn(self.other_admin.email, emails)
        self.assertIn(self.gr.email, emails)

    def test_superadmin_sees_all_non_superuser_staff(self):
        superadmin = StaffFactory.superadmin()
        self.client.force_authenticate(user=superadmin)
        url = reverse("staff-management-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        emails = [s["email"] for s in resp.data["results"]] if "results" in resp.data else [s["email"] for s in resp.data]
        self.assertIn(self.admin.email, emails)
        self.assertIn(self.other_admin.email, emails)

    def test_guest_relations_cannot_create_staff(self):
        self.client.force_authenticate(user=self.gr)
        url = reverse("staff-management-list")
        resp = self.client.post(url, {
            "username": "newstaff",
            "email": "new@example.com",
            "password": "password123",
            "role": "GUEST_RELATIONS",
        }, format="json")
        self.assertEqual(resp.status_code, 403)

    def test_admin_can_create_staff(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("staff-management-list")
        resp = self.client.post(url, {
            "username": "newstaff",
            "email": "newstaff@example.com",
            "password": "password123",
            "role": "GUEST_RELATIONS",
            "first_name": "New",
            "last_name": "Staff",
        }, format="json")
        self.assertEqual(resp.status_code, 201)
        staff = Staff.objects.get(username="newstaff")
        self.assertEqual(staff.hotel, self.hotel)
        self.assertEqual(staff.role, "GUEST_RELATIONS")

    def test_create_staff_password_is_hashed(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("staff-management-list")
        resp = self.client.post(url, {
            "username": "hashcheck",
            "email": "hash@example.com",
            "password": "plaintext123",
            "role": "GUEST_RELATIONS",
        }, format="json")
        self.assertEqual(resp.status_code, 201)
        staff = Staff.objects.get(username="hashcheck")
        self.assertNotEqual(staff.password, "plaintext123")
        self.assertTrue(staff.check_password("plaintext123"))

    def test_reset_password_action(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("staff-management-reset-password", kwargs={"pk": self.gr.id})
        resp = self.client.post(url, {"new_password": "newpass456"}, format="json")
        self.assertEqual(resp.status_code, 200)
        self.gr.refresh_from_db()
        self.assertTrue(self.gr.check_password("newpass456"))

    def test_reset_password_short_password_rejected(self):
        self.client.force_authenticate(user=self.admin)
        url = reverse("staff-management-reset-password", kwargs={"pk": self.gr.id})
        resp = self.client.post(url, {"new_password": "123"}, format="json")
        self.assertEqual(resp.status_code, 400)
