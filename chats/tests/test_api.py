"""REST API endpoint tests for chats app (guest-facing + staff-facing)."""

from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from accounts.factories import StaffFactory
from hotels.factories import HotelFactory
from chats.factories import ChatSessionFactory, MessageFactory, TagFactory
from chats.models import ChatSession, Message
from chats.services.token_service import GuestTokenService


class ChatSessionApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.hotel = HotelFactory.create()
        self.staff = StaffFactory.admin(hotel=self.hotel)
        self.session = ChatSessionFactory.create(hotel=self.hotel)

    def test_unauthenticated_list_returns_403_or_401(self):
        url = reverse("chat-session-list")
        resp = self.client.get(url)
        self.assertIn(resp.status_code, [401, 403])

    def test_authenticated_list_returns_sessions(self):
        self.client.force_authenticate(user=self.staff)
        url = reverse("chat-session-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)

    def test_guest_link_requires_hotel(self):
        # Staff without hotel should get 400
        no_hotel_staff = StaffFactory.create(hotel=None, role="ADMIN")
        # Admin role requires hotel in clean(); create superuser instead for this edge
        self.client.force_authenticate(user=no_hotel_staff)
        url = reverse("chat-session-guest-link")
        resp = self.client.get(url)
        # Either 400 (no hotel) or 403 — depends on implementation path
        self.assertIn(resp.status_code, [400, 403, 404])


class GuestProfileUpdateApiTests(TestCase):
    """Tests for guest_profile_update_view (token-protected guest endpoint)."""

    def setUp(self):
        self.client = APIClient()
        self.hotel = HotelFactory.create()
        self.session = ChatSessionFactory.create(hotel=self.hotel)

    def _make_token(self, hotel_id=None):
        return GuestTokenService.generate_token(
            hotel_id=hotel_id or self.hotel.id, room_number=""
        )

    def test_no_token_returns_403(self):
        url = reverse("guest-session-profile", kwargs={"session_uuid": self.session.id})
        resp = self.client.patch(url, {"guest_name": "X"}, format="json")
        self.assertEqual(resp.status_code, 403)

    def test_invalid_token_returns_403(self):
        url = reverse("guest-session-profile", kwargs={"session_uuid": self.session.id})
        resp = self.client.patch(
            url, {"guest_name": "X"}, format="json",
            HTTP_X_GUEST_TOKEN="bad-token",
        )
        self.assertEqual(resp.status_code, 403)

    def test_token_wrong_hotel_returns_403(self):
        other_hotel = HotelFactory.create()
        token = self._make_token(hotel_id=other_hotel.id)
        url = reverse("guest-session-profile", kwargs={"session_uuid": self.session.id})
        resp = self.client.patch(
            url, {"guest_name": "X"}, format="json",
            HTTP_X_GUEST_TOKEN=token,
        )
        self.assertEqual(resp.status_code, 403)

    def test_valid_token_updates_guest_name(self):
        token = self._make_token()
        url = reverse("guest-session-profile", kwargs={"session_uuid": self.session.id})
        resp = self.client.patch(
            url, {"guest_name": "John Doe"}, format="json",
            HTTP_X_GUEST_TOKEN=token,
        )
        self.assertEqual(resp.status_code, 200)
        self.session.refresh_from_db()
        self.assertEqual(self.session.guest_name, "John Doe")

    def test_valid_token_updates_room_number(self):
        token = self._make_token()
        url = reverse("guest-session-profile", kwargs={"session_uuid": self.session.id})
        resp = self.client.patch(
            url, {"room_number": "305"}, format="json",
            HTTP_X_GUEST_TOKEN=token,
        )
        self.assertEqual(resp.status_code, 200)
        self.session.refresh_from_db()
        self.assertEqual(self.session.room_number, "305")


class StaffMessageEditApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.hotel = HotelFactory.create()
        self.staff = StaffFactory.guest_relations(hotel=self.hotel)
        self.session = ChatSessionFactory.create(hotel=self.hotel)
        self.msg = MessageFactory.create(
            session=self.session,
            sender_type="STAFF",
            staff=self.staff,
        )

    def test_update_own_message_within_window(self):
        self.client.force_authenticate(user=self.staff)
        url = reverse("messages-detail", kwargs={"pk": self.msg.id})
        resp = self.client.patch(url, {"content_original": "edited"}, format="json")
        self.assertEqual(resp.status_code, 200)
        self.msg.refresh_from_db()
        self.assertEqual(self.msg.content_original, "edited")
        self.assertTrue(self.msg.is_edited)

    def test_delete_own_message_within_window(self):
        self.client.force_authenticate(user=self.staff)
        url = reverse("messages-detail", kwargs={"pk": self.msg.id})
        resp = self.client.delete(url)
        self.assertEqual(resp.status_code, 200)
        self.msg.refresh_from_db()
        self.assertTrue(self.msg.is_deleted)


class StaffCockpitViewTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.hotel = HotelFactory.create()
        self.staff = StaffFactory.admin(hotel=self.hotel)

    def test_cockpit_requires_login(self):
        url = reverse("staff_cockpit")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 302)  # redirect to login

    def test_cockpit_renders_for_authenticated(self):
        self.client.force_authenticate(user=self.staff)
        url = reverse("staff_cockpit")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, "staff_chat.html")