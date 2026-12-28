"""Guest-facing view tests (template rendering, URL resolution)."""

from django.test import TestCase
from django.urls import reverse

from hotels.factories import HotelFactory
from chats.factories import ChatSessionFactory


class GuestChatViewTests(TestCase):
    def setUp(self):
        self.hotel = HotelFactory.create()

    def test_guest_chat_base_url_renders(self):
        url = reverse("guest_chat_base")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, "guest_chat.html")

    def test_guest_chat_with_uuid_renders(self):
        session = ChatSessionFactory.create(hotel=self.hotel)
        url = reverse("guest_chat_detail", kwargs={"session_uuid": session.id})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertTemplateUsed(resp, "guest_chat.html")

    def test_guest_chat_with_token_in_querystring(self):
        from chats.services.token_service import GuestTokenService
        token = GuestTokenService.generate_token(hotel_id=self.hotel.id, room_number="")
        session = ChatSessionFactory.create(hotel=self.hotel)
        url = reverse("guest_chat_detail", kwargs={"session_uuid": session.id})
        resp = self.client.get(url, {"token": token})
        self.assertEqual(resp.status_code, 200)
        # Token should be in context
        self.assertEqual(resp.context["token"], token)
