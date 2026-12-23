"""Test factories for the chats app."""

import itertools
import uuid
from datetime import date, timedelta

from django.utils import timezone

from accounts.models import Staff
from accounts.factories import StaffFactory
from hotels.factories import HotelFactory
from .models import ChatSession, Message, Tag


class TagFactory:
    _counter = itertools.count(1)

    @classmethod
    def create(cls, hotel, name=None, color_code="#3B82F6", **kwargs):
        n = next(cls._counter)
        return Tag.objects.create(
            hotel=hotel,
            name=name or f"Tag {n}",
            color_code=color_code,
            **kwargs,
        )


class ChatSessionFactory:
    @classmethod
    def create(cls, hotel=None, **kwargs):
        hotel = hotel or HotelFactory.create()
        return ChatSession.objects.create(
            id=kwargs.pop("id", uuid.uuid4()),
            hotel=hotel,
            guest_name=kwargs.pop("guest_name", "Test Guest"),
            room_number=kwargs.pop("room_number", "101"),
            status=kwargs.pop("status", ChatSession.Status.ACTIVE),
            check_in_date=kwargs.pop("check_in_date", date.today() - timedelta(days=1)),
            check_out_date=kwargs.pop("check_out_date", date.today() + timedelta(days=2)),
            **kwargs,
        )


class MessageFactory:
    _counter = itertools.count(1)

    @classmethod
    def create(cls, session, sender_type=Message.SenderType.GUEST, staff=None, **kwargs):
        n = next(cls._counter)
        content = kwargs.pop("content_original", f"Message {n}")
        msg = Message(
            session=session,
            sender_type=sender_type,
            sender_staff=staff if sender_type == Message.SenderType.STAFF else None,
            content_original=content,
            content_translated=kwargs.pop("content_translated", None),
            detected_language=kwargs.pop("detected_language", None),
            is_delivered=kwargs.pop("is_delivered", True),
            is_read=kwargs.pop("is_read", False),
            is_deleted=kwargs.pop("is_deleted", False),
            is_edited=kwargs.pop("is_edited", False),
            **kwargs,
        )
        msg.save()
        return msg
