"""
chats/services/chat_service.py
Business logic for chat sessions and messages, and WebSocket notification service.
"""

from datetime import time
from typing import Any, Optional

from asgiref.sync import async_to_sync  # Allows an asynchronous function to be called within a synchronous function.
from channels.layers import get_channel_layer  # An object that connects the HTTP layer to the WebSocket layer.

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from ..models import ChatSession, Message, Tag
from ..utils import generate_guest_qr_token

class ChatService:
    """Service responsible for managing status changes to chat sessions."""

    @staticmethod
    def archive_expired_sessions(hotel: Any) -> int:
        """Archives active sessions whose checkout date has passed or whose checkout day has passed 12:00."""
        if not hotel:
            return 0

        now = timezone.now()
        today = now.date()
        current_time = now.time()

        date_condition = Q(check_out_date__lt=today)
        if current_time >= time(12, 0, 0):
            date_condition |= Q(check_out_date=today)

        expired_qs = ChatSession.objects.filter(
            hotel=hotel,
            status=ChatSession.Status.ACTIVE,
            check_out_date__isnull=False,
        ).filter(date_condition)

        return expired_qs.update(status=ChatSession.Status.ARCHIVED, updated_at=now)


    @staticmethod
    def build_guest_qr_payload(hotel: Any, base_url_builder: Any) -> dict[str, str]:
        """Generates a general guest QR link token and full URL for the hotel."""
        if not hotel:
            raise ValidationError("No hotel is associated with this staff member.")

        token = generate_guest_qr_token(hotel_id=hotel.id, room_number="")
        guest_url = base_url_builder(f"/chats/guest/?token={token}")

        return {
            "hotel_name": hotel.name,
            "token": token,
            "guest_url": guest_url,
        }

    @staticmethod
    def add_tag_to_session(session: ChatSession, tag_id: Any, hotel: Any) -> ChatSession:
        """Adds a tag to the session after verifying tenant isolation."""
        if not tag_id:
            raise ValidationError("The tag_id parameter is required.")

        try:
            tag = Tag.objects.get(id=tag_id, hotel=hotel)
        except Tag.DoesNotExist as exc:
            raise ValidationError("Invalid or unauthorized tag ID.") from exc

        session.tags.add(tag)
        return session


    @staticmethod
    def change_session_status(session: ChatSession, target_status: str) -> ChatSession:
        """Updates the session status to ACTIVE or ARCHIVED."""
        valid_statuses = {ChatSession.Status.ACTIVE, ChatSession.Status.ARCHIVED}

        if target_status not in valid_statuses:
            raise ValidationError(f"Invalid session status: {target_status}")

        session.status = target_status
        session.save(update_fields=["status", "updated_at"])  
        return session

    @classmethod
    @transaction.atomic
    def update_guest_profile(
        cls,
        session: ChatSession,
        guest_name: Optional[str],
        room_number: Optional[str],
    ) -> ChatSession:
        session.guest_name = guest_name
        session.room_number = room_number
        session.save(update_fields=["guest_name", "room_number", "updated_at"])

        transaction.on_commit(
            lambda: cls._broadcast_session_meta_event(session)
        )
        return session

    @staticmethod
    def _broadcast_session_meta_event(session: ChatSession) -> None:
        """Sends session metadata updates to guest and staff WebSocket groups."""
        channel_layer = get_channel_layer()
        if not channel_layer or not session.hotel_id:
            return

        payload = {
            "type": "session_meta_updated",
            "session_uuid": str(session.pk),
            "guest_name": session.guest_name,
            "room_number": session.room_number,
            "status": session.status,
            "updated_at": session.updated_at.isoformat() if session.updated_at else None,
        }

        guest_group = f"session_{session.pk}"
        staff_group = f"hotel_{session.hotel_id}_staff"

        async_to_sync(channel_layer.group_send)(guest_group, payload)
        async_to_sync(channel_layer.group_send)(staff_group, payload)


class MessageService:
    """Service for message read status, editing, deletion, and WebSocket broadcasting."""


    @staticmethod
    def mark_guest_messages_as_read(session_id: Any) -> int:
        """Marks unread guest messages in the specified session as read."""
        return Message.objects.filter(
            session_id=session_id,
            sender_type=Message.SenderType.GUEST,
            is_read=False,
        ).update(is_read=True)

    @classmethod
    @transaction.atomic
    def edit_staff_message(cls, message: Message, cleaned_content: str) -> Message:
        """Updates and broadcasts a staff message after checking the 10-minute rule."""
        if not message.can_be_edited_or_deleted_by_staff():
            raise PermissionDenied(
                "Message could not be edited (the 10-minute time limit may have been exceeded)."
            )

        message.content_original = cleaned_content
        message.is_edited = True
        message.edited_at = timezone.now()
        message.save(update_fields=["content_original", "is_edited", "edited_at"])

        transaction.on_commit(
            lambda: cls._broadcast_message_event(message, "message_edited")
        )
        return message

    @classmethod
    @transaction.atomic
    def delete_staff_message(cls, message: Message) -> Message:
        """Soft-deletes and broadcasts a message after checking the 10-minute rule."""
        if not message.can_be_edited_or_deleted_by_staff():
            raise PermissionDenied(
                "Message could not be deleted (the 10-minute time limit may have been exceeded)."
            )

        message.is_deleted = True
        message.save(update_fields=["is_deleted"])

        transaction.on_commit(
            lambda: cls._broadcast_message_event(message, "message_deleted")
        )
        return message

    @staticmethod
    def _broadcast_message_event(message_obj: Message, event_type: str) -> None:
        """Sends real-time message events to guest and staff WebSocket groups."""
        channel_layer = get_channel_layer()
        if not channel_layer:
            return

        payload = {
            "type": event_type,
            "message_id": str(message_obj.pk),
            "id": str(message_obj.pk),
            "session_uuid": str(message_obj.session.pk),
            "content": message_obj.content_original,
            "is_deleted": message_obj.is_deleted,
            "is_edited": message_obj.is_edited,
            "created_at": (
                message_obj.created_at.isoformat() if message_obj.created_at else None
            ),
        }

        guest_group = f"session_{message_obj.session.pk}"
        staff_group = f"hotel_{message_obj.session.hotel.pk}_staff"

        async_to_sync(channel_layer.group_send)(guest_group, payload)
        async_to_sync(channel_layer.group_send)(staff_group, payload)