"""
Cross-tenant isolation tests: a staff user from Hotel A must NEVER see or
modify data belonging to Hotel B. These are the most important security tests.
"""

from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from accounts.factories import StaffFactory
from hotels.factories import HotelFactory
from chats.factories import ChatSessionFactory, MessageFactory, TagFactory
from chats.models import ChatSession, Message, Tag


class TenantIsolationBase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.hotel_a = HotelFactory.create(name="Hotel A")
        self.hotel_b = HotelFactory.create(name="Hotel B")

        self.staff_a = StaffFactory.admin(hotel=self.hotel_a)
        self.staff_b = StaffFactory.admin(hotel=self.hotel_b)

        # Data for hotel A
        self.session_a = ChatSessionFactory.create(hotel=self.hotel_a, guest_name="Guest A")
        self.tag_a = TagFactory.create(hotel=self.hotel_a, name="VIP-A")
        self.msg_a = MessageFactory.create(
            session=self.session_a, sender_type="STAFF", staff=self.staff_a
        )

        # Data for hotel B
        self.session_b = ChatSessionFactory.create(hotel=self.hotel_b, guest_name="Guest B")
        self.tag_b = TagFactory.create(hotel=self.hotel_b, name="VIP-B")
        self.msg_b = MessageFactory.create(
            session=self.session_b, sender_type="STAFF", staff=self.staff_b
        )


class ChatSessionViewSetIsolationTests(TenantIsolationBase):
    def test_list_only_returns_own_hotel_sessions(self):
        self.client.force_authenticate(user=self.staff_a)
        url = reverse("chat-session-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        ids = [s["id"] for s in resp.data["results"]] if "results" in resp.data else [s["id"] for s in resp.data]
        # session_b must not appear
        str_b = str(self.session_b.id)
        self.assertNotIn(str_b, ids)

    def test_retrieve_foreign_session_returns_404(self):
        self.client.force_authenticate(user=self.staff_a)
        url = reverse("chat-session-detail", kwargs={"pk": self.session_b.id})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 404)

    def test_assign_meta_foreign_session_returns_404(self):
        self.client.force_authenticate(user=self.staff_a)
        url = reverse("chat-session-assign-meta", kwargs={"pk": self.session_b.id})
        resp = self.client.post(url, {"guest_name": "Hacked"}, format="json")
        self.assertEqual(resp.status_code, 404)

    def test_add_tag_foreign_session_returns_404(self):
        self.client.force_authenticate(user=self.staff_a)
        url = reverse("chat-session-add-tag", kwargs={"pk": self.session_b.id})
        resp = self.client.post(url, {"tag_id": str(self.tag_a.id)}, format="json")
        self.assertEqual(resp.status_code, 404)

    def test_archive_foreign_session_returns_404(self):
        self.client.force_authenticate(user=self.staff_a)
        url = reverse("chat-session-archive", kwargs={"pk": self.session_b.id})
        resp = self.client.post(url, {}, format="json")
        self.assertEqual(resp.status_code, 404)


class TagViewSetIsolationTests(TenantIsolationBase):
    def test_list_only_own_tags(self):
        self.client.force_authenticate(user=self.staff_a)
        url = reverse("tag-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        names = [t["name"] for t in resp.data["results"]] if "results" in resp.data else [t["name"] for t in resp.data]
        self.assertIn("VIP-A", names)
        self.assertNotIn("VIP-B", names)

    def test_retrieve_foreign_tag_returns_404(self):
        self.client.force_authenticate(user=self.staff_a)
        url = reverse("tag-detail", kwargs={"pk": self.tag_b.id})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 404)

    def test_create_tag_assigns_to_own_hotel(self):
        self.client.force_authenticate(user=self.staff_a)
        url = reverse("tag-list")
        resp = self.client.post(url, {"name": "NewTag", "color_code": "#FF0000"}, format="json")
        self.assertEqual(resp.status_code, 201)
        tag = Tag.objects.get(id=resp.data["id"])
        self.assertEqual(tag.hotel, self.hotel_a)


class MessageViewSetIsolationTests(TenantIsolationBase):
    def test_retrieve_foreign_message_returns_404(self):
        self.client.force_authenticate(user=self.staff_a)
        url = reverse("messages-detail", kwargs={"pk": self.msg_b.id})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 404)

    def test_update_foreign_message_returns_404(self):
        self.client.force_authenticate(user=self.staff_a)
        url = reverse("messages-detail", kwargs={"pk": self.msg_b.id})
        resp = self.client.patch(url, {"content_original": "hacked"}, format="json")
        self.assertEqual(resp.status_code, 404)


class CannedResponseIsolationTests(TestCase):
    """Hotels app canned responses isolation."""

    def setUp(self):
        from hotels.models import CannedResponse
        self.client = APIClient()
        self.hotel_a = HotelFactory.create()
        self.hotel_b = HotelFactory.create()
        self.staff_a = StaffFactory.admin(hotel=self.hotel_a)
        self.staff_b = StaffFactory.admin(hotel=self.hotel_b)
        self.cr_a = CannedResponse.objects.create(hotel=self.hotel_a, title="A", content="a")
        self.cr_b = CannedResponse.objects.create(hotel=self.hotel_b, title="B", content="b")

    def test_list_only_own_canned_responses(self):
        self.client.force_authenticate(user=self.staff_a)
        url = reverse("canned-responses-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        titles = [c["title"] for c in resp.data["results"]] if "results" in resp.data else [c["title"] for c in resp.data]
        self.assertIn("A", titles)
        self.assertNotIn("B", titles)

    def test_retrieve_foreign_canned_returns_404(self):
        self.client.force_authenticate(user=self.staff_a)
        url = reverse("canned-responses-detail", kwargs={"pk": self.cr_b.id})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 404)

    def test_create_assigns_own_hotel(self):
        self.client.force_authenticate(user=self.staff_a)
        url = reverse("canned-responses-list")
        resp = self.client.post(url, {"title": "New", "content": "text"}, format="json")
        self.assertEqual(resp.status_code, 201)
        from hotels.models import CannedResponse
        cr = CannedResponse.objects.get(id=resp.data["id"])
        self.assertEqual(cr.hotel, self.hotel_a)
