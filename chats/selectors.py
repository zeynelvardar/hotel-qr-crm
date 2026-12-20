"""
chats/selectors.py
Database read operations (query layer) and N+1 query optimization.
"""

from typing import Any

from django.db.models import Count, Prefetch, Q, QuerySet

from .models import ChatSession, Message


def get_hotel_chat_sessions(hotel: Any) -> QuerySet[ChatSession]:
    """
    Retrieves chat sessions belonging to a specific hotel, including unread guest
    message counts and the latest messages, while minimizing database queries.
    """
    if not hotel:
        return ChatSession.objects.none()

    last_messages = Message.objects.filter(is_deleted=False).order_by("-created_at")

    return (
        ChatSession.objects.filter(hotel=hotel)
        .annotate(
            unread_count=Count(
                "messages",
                filter=Q(
                    messages__sender_type=Message.SenderType.GUEST,
                    messages__is_read=False,
                    messages__is_deleted=False,
                ),
                distinct=True,
            )
        )
        .prefetch_related(
            "tags",
            Prefetch(
                "messages",
                queryset=last_messages,
                to_attr="prefetched_last_message_list",
            ),
        )
        .order_by("-updated_at", "-id")
    )


def get_session_messages(session_id: Any) -> QuerySet[Message]:
    """
    Retrieves all messages belonging to the specified chat session
    in chronological order.
    """
    return Message.objects.filter(session_id=session_id).order_by("created_at")