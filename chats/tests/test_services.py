"""Service-layer tests: ChatService, MessageService, GuestTokenService."""

from datetime import timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from accounts.factories import StaffFactory
from hotels.factories import HotelFactory
from chats.factories import ChatSessionFactory, MessageFactory, TagFactory
from chats.models import ChatSession, Message
from chats.services.chat_service import ChatService, MessageService
from chats.services.token_service import GuestTokenService


class GuestTokenServiceTests(TestCase):
    def test_generate_and_decode_roundtrip(self):
        token = GuestTokenService.generate_token(hotel_id=42, room_number="205")
        payload = GuestTokenService.decode_token(token)
        self.assertEqual(payload["hotel_id"], "42")
        self.assertEqual(payload["room"], "205")

    def test_decode_invalid_token_raises(self):
        from django.core import signing
        with self.assertRaises(signing.BadSignature):
            GuestTokenService.decode_token("not-a-valid-token")

    def test_decode_with_max_age(self):
        from django.core import signing
        token = GuestTokenService.generate_token(hotel_id=1, room_number="")
        # Immediately valid
        payload = GuestTokenService.decode_token(token, max_age=60)
        self.assertIsNotNone(payload)


class ChatServiceBuildQrPayloadTests(TestCase):
    def setUp(self):
        self.hotel = HotelFactory.create(name="Grand Hotel")

    def test_build_guest_qr_payload_returns_url_and_token(self):
        payload = ChatService.build_guest_qr_payload(
            hotel=self.hotel,
            base_url_builder=lambda path: f"https://example.com{path}",
        )
        self.assertEqual(payload["hotel_name"], "Grand Hotel")
        self.assertIn("token", payload)
        self.assertIn("/chats/guest/", payload["guest_url"])
        self.assertIn(payload["token"], payload["guest_url"])

    def test_build_guest_qr_payload_no_hotel_raises(self):
        with self.assertRaises(ValidationError):
            ChatService.build_guest_qr_payload(hotel=None, base_url_builder=lambda p: p)


class ChatServiceAddTagTests(TestCase):
    def setUp(self):
        self.hotel = HotelFactory.create()
        self.session = ChatSessionFactory.create(hotel=self.hotel)
        self.tag = TagFactory.create(hotel=self.hotel, name="VIP")

    def test_add_tag_same_hotel_succeeds(self):
        updated = ChatService.add_tag_to_session(
            session=self.session, tag_id=self.tag.id, hotel=self.hotel
        )
        self.assertIn(self.tag, updated.tags.all())

    def test_add_tag_missing_tag_id_raises(self):
        with self.assertRaises(ValidationError):
            ChatService.add_tag_to_session(session=self.session, tag_id=None, hotel=self.hotel)

    def test_add_tag_foreign_hotel_raises(self):
        other_hotel = HotelFactory.create()
        foreign_tag = TagFactory.create(hotel=other_hotel, name="Foreign")
        with self.assertRaises(ValidationError):
            ChatService.add_tag_to_session(
                session=self.session, tag_id=foreign_tag.id, hotel=self.hotel
            )


class ChatServiceChangeStatusTests(TestCase):
    def setUp(self):
        self.session = ChatSessionFactory.create()

    def test_change_status_to_archived(self):
        updated = ChatService.change_session_status(
            session=self.session, target_status=ChatSession.Status.ARCHIVED
        )
        self.assertEqual(updated.status, ChatSession.Status.ARCHIVED)

    def test_change_status_invalid_raises(self):
        with self.assertRaises(ValidationError):
            ChatService.change_session_status(
                session=self.session, target_status="INVALID"
            )


class MessageServiceTests(TransactionTestCase):
    """TransactionTestCase needed for transaction.on_commit callbacks."""

    def setUp(self):
        self.hotel = HotelFactory.create()
        self.session = ChatSessionFactory.create(hotel=self.hotel)
        self.staff = StaffFactory.guest_relations(hotel=self.hotel)

    def test_mark_guest_messages_as_read(self):
        MessageFactory.create(session=self.session, sender_type=Message.SenderType.GUEST, is_read=False)
        MessageFactory.create(session=self.session, sender_type=Message.SenderType.GUEST, is_read=False)
        MessageFactory.create(session=self.session, sender_type=Message.SenderType.STAFF, is_read=False)

        count = MessageService.mark_guest_messages_as_read(session_id=self.session.id)
        # Only guest messages marked; staff untouched
        self.assertEqual(count, 2)
        self.assertEqual(
            Message.objects.filter(session=self.session, sender_type="GUEST", is_read=True).count(),
            2,
        )
        self.assertEqual(
            Message.objects.filter(session=self.session, sender_type="STAFF", is_read=False).count(),
            1,
        )

    def test_edit_staff_message_within_window(self):
        msg = MessageFactory.create(
            session=self.session,
            sender_type=Message.SenderType.STAFF,
            staff=self.staff,
        )
        updated = MessageService.edit_staff_message(msg, "Updated content")
        self.assertEqual(updated.content_original, "Updated content")
        self.assertTrue(updated.is_edited)
        self.assertIsNotNone(updated.edited_at)

    def test_edit_staff_message_after_window_denied(self):
        msg = MessageFactory.create(
            session=self.session,
            sender_type=Message.SenderType.STAFF,
            staff=self.staff,
        )
        old = timezone.now() - timedelta(seconds=601)
        Message.objects.filter(pk=msg.pk).update(created_at=old)
        msg.refresh_from_db()
        with self.assertRaises(PermissionDenied):
            MessageService.edit_staff_message(msg, "Too late")

    def test_delete_staff_message_within_window(self):
        msg = MessageFactory.create(
            session=self.session,
            sender_type=Message.SenderType.STAFF,
            staff=self.staff,
        )
        updated = MessageService.delete_staff_message(msg)
        self.assertTrue(updated.is_deleted)

    def test_delete_guest_message_denied(self):
        msg = MessageFactory.create(
            session=self.session,
            sender_type=Message.SenderType.GUEST,
        )
        with self.assertRaises(PermissionDenied):
            MessageService.delete_staff_message(msg)
