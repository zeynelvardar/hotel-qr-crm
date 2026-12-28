"""Selector query optimization + serializer validation tests."""

from django.test import TestCase

from accounts.factories import StaffFactory
from hotels.factories import HotelFactory
from chats.factories import ChatSessionFactory, MessageFactory, TagFactory
from chats.models import ChatSession, Message
from chats.selectors import get_hotel_chat_sessions, get_session_messages
from chats.serializers import (
    ChatSessionSerializer,
    GuestProfileUpdateSerializer,
    MessageSerializer,
    MessageUpdateSerializer,
    SessionUpdateSerializer,
    TagSerializer,
)


class SelectorTests(TestCase):
    def setUp(self):
        self.hotel = HotelFactory.create()
        self.other_hotel = HotelFactory.create()

    def test_get_hotel_chat_sessions_only_returns_own_hotel(self):
        ChatSessionFactory.create(hotel=self.hotel, guest_name="A")
        ChatSessionFactory.create(hotel=self.other_hotel, guest_name="B")
        qs = get_hotel_chat_sessions(hotel=self.hotel)
        self.assertEqual(qs.count(), 1)
        self.assertEqual(qs.first().hotel, self.hotel)

    def test_get_hotel_chat_sessions_none_hotel_returns_empty(self):
        ChatSessionFactory.create()
        self.assertEqual(get_hotel_chat_sessions(hotel=None).count(), 0)

    def test_unread_count_annotation_counts_only_unread_guest(self):
        session = ChatSessionFactory.create(hotel=self.hotel)
        MessageFactory.create(session=session, sender_type="GUEST", is_read=False)
        MessageFactory.create(session=session, sender_type="GUEST", is_read=True)
        MessageFactory.create(session=session, sender_type="STAFF", is_read=False)
        MessageFactory.create(session=session, sender_type="GUEST", is_read=False, is_deleted=True)

        qs = get_hotel_chat_sessions(hotel=self.hotel)
        obj = qs.first()
        # unread guest, not deleted -> only 1
        self.assertEqual(obj.unread_count, 1)

    def test_get_session_messages_ordered_chronologically(self):
        session = ChatSessionFactory.create(hotel=self.hotel)
        m1 = MessageFactory.create(session=session, content_original="first")
        m2 = MessageFactory.create(session=session, content_original="second")
        qs = get_session_messages(session_id=session.id)
        contents = [m.content_original for m in qs]
        self.assertEqual(contents, ["first", "second"])


class MessageSerializerTests(TestCase):
    def setUp(self):
        self.hotel = HotelFactory.create()
        self.session = ChatSessionFactory.create(hotel=self.hotel)

    def test_validate_content_original_empty_raises(self):
        s = MessageSerializer(data={"session": self.session.id, "sender_type": "GUEST", "content_original": "   "})
        self.assertFalse(s.is_valid())
        self.assertIn("content_original", s.errors)

    def test_validate_content_original_too_long_raises(self):
        s = MessageSerializer(data={
            "session": self.session.id,
            "sender_type": "GUEST",
            "content_original": "x" * 2001,
        })
        self.assertFalse(s.is_valid())

    def test_validate_content_original_strips_whitespace(self):
        s = MessageSerializer(data={
            "session": self.session.id,
            "sender_type": "GUEST",
            "content_original": "  hello  ",
        })
        self.assertTrue(s.is_valid(), s.errors)
        self.assertEqual(s.validated_data["content_original"], "hello")


class MessageUpdateSerializerTests(TestCase):
    def test_content_field_alias_accepted(self):
        s = MessageUpdateSerializer(data={"content": "new text"})
        self.assertTrue(s.is_valid(), s.errors)
        self.assertEqual(s.validated_data["cleaned_content"], "new text")

    def test_content_original_field_accepted(self):
        s = MessageUpdateSerializer(data={"content_original": "orig"})
        self.assertTrue(s.is_valid(), s.errors)

    def test_both_empty_raises(self):
        s = MessageUpdateSerializer(data={})
        self.assertFalse(s.is_valid())

    def test_blank_content_raises(self):
        s = MessageUpdateSerializer(data={"content": "   "})
        self.assertFalse(s.is_valid())

    def test_too_long_raises(self):
        s = MessageUpdateSerializer(data={"content": "x" * 2001})
        self.assertFalse(s.is_valid())


class TagSerializerTests(TestCase):
    def setUp(self):
        self.hotel = HotelFactory.create()

    def test_serializer_fields(self):
        tag = TagFactory.create(hotel=self.hotel, name="VIP")
        data = TagSerializer(tag).data
        self.assertIn("id", data)
        self.assertIn("name", data)
        self.assertIn("color_code", data)
        # hotel is not exposed in serializer fields
        self.assertNotIn("hotel", data)


class SessionUpdateSerializerTests(TestCase):
    def setUp(self):
        self.hotel = HotelFactory.create()
        self.other_hotel = HotelFactory.create()
        self.session = ChatSessionFactory.create(hotel=self.hotel)
        self.tag_same = TagFactory.create(hotel=self.hotel, name="VIP")
        self.tag_foreign = TagFactory.create(hotel=self.other_hotel, name="Foreign")

    def test_validate_tags_rejects_foreign_hotel_tag(self):
        s = SessionUpdateSerializer(
            instance=self.session,
            data={"tags": [self.tag_foreign.id]},
            partial=True,
        )
        self.assertFalse(s.is_valid())
        self.assertIn("tags", s.errors)

    def test_validate_tags_accepts_same_hotel_tag(self):
        s = SessionUpdateSerializer(
            instance=self.session,
            data={"tags": [self.tag_same.id]},
            partial=True,
        )
        self.assertTrue(s.is_valid(), s.errors)

    def test_validate_room_number_uppercases(self):
        s = SessionUpdateSerializer(instance=self.session, data={"room_number": "abc"}, partial=True)
        self.assertTrue(s.is_valid(), s.errors)
        self.assertEqual(s.validated_data["room_number"], "ABC")

    def test_validate_check_out_before_check_in_raises(self):
        s = SessionUpdateSerializer(
            instance=self.session,
            data={"check_in_date": "2025-06-10", "check_out_date": "2025-06-05"},
            partial=True,
        )
        self.assertFalse(s.is_valid())

    def test_validate_check_out_in_past_raises(self):
        s = SessionUpdateSerializer(
            instance=self.session,
            data={"check_out_date": "2020-01-01"},
            partial=True,
        )
        self.assertFalse(s.is_valid())


class GuestProfileUpdateSerializerTests(TestCase):
    def test_room_pending_sets_cleaned_room_none(self):
        s = GuestProfileUpdateSerializer(data={"room_pending": True})
        self.assertTrue(s.is_valid(), s.errors)
        self.assertIsNone(s.validated_data["cleaned_room_number"])

    def test_room_number_normalized_upper(self):
        s = GuestProfileUpdateSerializer(data={"room_number": "  abc  "})
        self.assertTrue(s.is_valid(), s.errors)
        self.assertEqual(s.validated_data["cleaned_room_number"], "ABC")

    def test_guest_name_stripped(self):
        s = GuestProfileUpdateSerializer(data={"guest_name": "  John  "})
        self.assertTrue(s.is_valid(), s.errors)
        self.assertEqual(s.validated_data["guest_name"], "John")

    def test_empty_guest_name_becomes_none(self):
        s = GuestProfileUpdateSerializer(data={"guest_name": "   "})
        self.assertTrue(s.is_valid(), s.errors)
        self.assertIsNone(s.validated_data["guest_name"])
