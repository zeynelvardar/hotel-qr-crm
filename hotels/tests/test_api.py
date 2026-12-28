"""CannedResponseViewSet API tests."""

from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from accounts.factories import StaffFactory
from hotels.factories import HotelFactory
from hotels.models import CannedResponse


class CannedResponseApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.hotel = HotelFactory.create()
        self.other_hotel = HotelFactory.create()
        self.staff = StaffFactory.admin(hotel=self.hotel)
        self.other_staff = StaffFactory.admin(hotel=self.other_hotel)

    def test_unauthenticated_returns_401_or_403(self):
        url = reverse("canned-responses-list")
        resp = self.client.get(url)
        self.assertIn(resp.status_code, [401, 403])

    def test_list_only_own_hotel(self):
        CannedResponse.objects.create(hotel=self.hotel, title="Mine", content="m")
        CannedResponse.objects.create(hotel=self.other_hotel, title="Theirs", content="t")
        self.client.force_authenticate(user=self.staff)
        url = reverse("canned-responses-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        titles = [c["title"] for c in resp.data["results"]] if "results" in resp.data else [c["title"] for c in resp.data]
        self.assertIn("Mine", titles)
        self.assertNotIn("Theirs", titles)

    def test_create_assigns_own_hotel(self):
        self.client.force_authenticate(user=self.staff)
        url = reverse("canned-responses-list")
        resp = self.client.post(url, {"title": "New", "content": "text"}, format="json")
        self.assertEqual(resp.status_code, 201)
        cr = CannedResponse.objects.get(id=resp.data["id"])
        self.assertEqual(cr.hotel, self.hotel)

    def test_staff_without_hotel_gets_empty_list(self):
        # Guest relations without hotel assignment shouldn't see data
        orphan = StaffFactory.create(hotel=None, role="GUEST_RELATIONS")
        self.client.force_authenticate(user=orphan)
        url = reverse("canned-responses-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data.get("results", resp.data)), 0)
