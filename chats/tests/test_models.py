"""Model-level tests for chats app: ChatSession, Message, Tag."""

import uuid
from datetime import date, timedelta
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from accounts.factories import StaffFactory
from hotels.factories import HotelFactory
from chats.factories import ChatSessionFactory, MessageFactory, TagFactory
from chats.models import ChatSession, Message, Tag


class TagModelTests(TestCase):
    def setUp(self):
        self.hotel = HotelFactory.create()

    def test_tag_str_includes_hotel_name(self):
        tag = TagFactory.create(hotel=self.hotel, name="VIP")
        self.assertIn("VIP", str(tag))
        self.assertIn(self.hotel.name, str(tag))

    def test_unique_constraint_same_hotel_same_name(self):
        TagFactory.create(hotel=self.hotel, name="VIP")
        with self.assertRaises(Exception):  # IntegrityError
            TagFactory.create(hotel=self.hotel, name="VIP")

    def test_same_name_allowed_different_hotels(self):
        other = HotelFactory.create()
        TagFactory.create(hotel=self.hotel, name="VIP")
        tag2 = TagFactory.create(hotel=other, name="VIP")
        self.assertEqual(tag2.hotel, other)


class ChatSessionModelTests(TestCase):
    def setUp(self):
        self.hotel = HotelFactory.create()

    def test_session_str_with_guest_and_room(self):
        session = ChatSessionFactory.create(
            hotel=self.hotel, guest_name="Ahmet", room_number="205"
        )
        s = str(session)
        self.assertIn("Ahmet", s)
        self.assertIn("205", s)
        self.assertIn(self.hotel.name, s)

    def test_session_str_anonymous(self):
        session = ChatSessionFactory.create(hotel=self.hotel, guest_name=None, room_number=None)
        s = str(session)
        self.assertIn("Unnamed Guest", s)
        self.assertIn("Room Unassigned", s)

    def test_auto_archive_no_checkout_date(self):
        session = ChatSessionFactory.create(
            hotel=self.hotel, check_out_date=None, status=ChatSession.Status.ACTIVE
        )
        self.assertFalse(session.auto_archive_if_expired())
        session.refresh_from_db()
        self.assertEqual(session.status, ChatSession.Status.ACTIVE)

    def test_auto_archive_already_archived(self):
        session = ChatSessionFactory.create(
            hotel=self.hotel,
            check_out_date=date.today() - timedelta(days=1),
            status=ChatSession.Status.ARCHIVED,
        )
        self.assertFalse(session.auto_archive_if_expired())

    def test_auto_archive_checkout_in_future(self):
        session = ChatSessionFactory.create(
            hotel=self.hotel,
            check_out_date=date.today() + timedelta(days=5),
            status=ChatSession.Status.ACTIVE,
        )
        self.assertFalse(session.auto_archive_if_expired())
        session.refresh_from_db()
        self.assertEqual(session.status, ChatSession.Status.ACTIVE)

    def test_auto_archive_checkout_passed(self):
        session = ChatSessionFactory.create(
            hotel=self.hotel,
            check_out_date=date.today() - timedelta(days=1),
            status=ChatSession.Status.ACTIVE,
        )
        self.assertTrue(session.auto_archive_if_expired())
        session.refresh_from_db()
        self.assertEqual(session.status, ChatSession.Status.ARCHIVED)

    def test_auto_archive_checkout_today_before_noon(self):
        """Checkout today, time < 12:00 -> NOT archived."""
        session = ChatSessionFactory.create(
            hotel=self.hotel,
            check_out_date=date.today(),
            status=ChatSession.Status.ACTIVE,
        )
        fake_now = timezone.make_aware(
            timezone.datetime.combine(date.today(), timezone.datetime.min.time()).replace(hour=10)
        )
        with patch("chats.models.timezone.now", return_value=fake_now):
            self.assertFalse(session.auto_archive_if_expired())


    def test_clean_rejects_cross_hotel_tag(self):
        other_hotel = HotelFactory.create()
        foreign_tag = TagFactory.create(hotel=other_hotel, name="Foreign")
        session = ChatSessionFactory.create(hotel=self.hotel)

        session.tags.add(foreign_tag)
        with self.assertRaises(ValidationError) as ctx:
            session.clean()
        self.assertIn("another hotel", str(ctx.exception).lower())

    def test_clean_allows_same_hotel_tag(self):
        tag = TagFactory.create(hotel=self.hotel, name="VIP")
        session = ChatSessionFactory.create(hotel=self.hotel)
        session.tags.add(tag)
        # Should not raise
        session.clean()


class MessageModelTests(TestCase):
    def setUp(self):
        self.hotel = HotelFactory.create()
        self.session = ChatSessionFactory.create(hotel=self.hotel)
        self.staff = StaffFactory.guest_relations(hotel=self.hotel)

    def test_can_edit_guest_message_returns_false(self):
        msg = MessageFactory.create(session=self.session, sender_type=Message.SenderType.GUEST)
        self.assertFalse(msg.can_be_edited_or_deleted_by_staff())

    def test_can_edit_deleted_message_returns_false(self):
        msg = MessageFactory.create(
            session=self.session,
            sender_type=Message.SenderType.STAFF,
            staff=self.staff,
            is_deleted=True,
        )
        self.assertFalse(msg.can_be_edited_or_deleted_by_staff())

    def test_can_edit_staff_message_within_10min(self):
        msg = MessageFactory.create(
            session=self.session,
            sender_type=Message.SenderType.STAFF,
            staff=self.staff,
        )
        # created_at is now -> within window
        self.assertTrue(msg.can_be_edited_or_deleted_by_staff())

    def test_cannot_edit_staff_message_after_10min(self):
        msg = MessageFactory.create(
            session=self.session,
            sender_type=Message.SenderType.STAFF,
            staff=self.staff,
        )
        # Manually age the message beyond 600s
        old_time = timezone.now() - timedelta(seconds=601)
        Message.objects.filter(pk=msg.pk).update(created_at=old_time)
        msg.refresh_from_db()
        self.assertFalse(msg.can_be_edited_or_deleted_by_staff())

    def test_message_str(self):
        msg = MessageFactory.create(session=self.session, sender_type=Message.SenderType.GUEST)
        s = str(msg)
        self.assertIn("GUEST", s)
        self.assertIn(str(self.session.id), s)


class ChatSessionServiceArchiveTests(TestCase):
    """Tests for ChatService.archive_expired_sessions batch logic."""

    def setUp(self):
        from chats.services.chat_service import ChatService  # noqa
        self.hotel = HotelFactory.create()
        self.other_hotel = HotelFactory.create()

    def test_archive_expired_sessions_only_affects_target_hotel(self):
        from chats.services.chat_service import ChatService

        yesterday = date.today() - timedelta(days=1)
        s1 = ChatSessionFactory.create(
            hotel=self.hotel, check_out_date=yesterday, status=ChatSession.Status.ACTIVE
        )
        s2 = ChatSessionFactory.create(
            hotel=self.other_hotel, check_out_date=yesterday, status=ChatSession.Status.ACTIVE
        )
        count = ChatService.archive_expired_sessions(hotel=self.hotel)
        self.assertEqual(count, 1)
        s1.refresh_from_db()
        s2.refresh_from_db()
        self.assertEqual(s1.status, ChatSession.Status.ARCHIVED)
        self.assertEqual(s2.status, ChatSession.Status.ACTIVE)  # other hotel untouched

    def test_archive_expired_sessions_no_hotel_returns_zero(self):
        from chats.services.chat_service import ChatService
        self.assertEqual(ChatService.archive_expired_sessions(hotel=None), 0)

    def test_archive_expired_sessions_skips_null_checkout(self):
        from chats.services.chat_service import ChatService
        ChatSessionFactory.create(
            hotel=self.hotel, check_out_date=None, status=ChatSession.Status.ACTIVE
        )
        count = ChatService.archive_expired_sessions(hotel=self.hotel)
        self.assertEqual(count, 0)
