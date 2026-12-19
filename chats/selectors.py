"""
chats/selectors.py
Veritabanı okuma (Query) ve N+1 optimizasyon katmanı.
"""

from typing import Any

from django.db.models import Count, Prefetch, Q, QuerySet

from .models import ChatSession, Message


def get_hotel_chat_sessions(hotel: Any) -> QuerySet[ChatSession]:
    """
    Belirli bir otele ait sohbet oturumlarını, okunmamış misafir mesajı sayıları
    ve son mesajlarıyla birlikte tek sorgu optimizasyonuyla getirir.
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
    """Belirtilen oturuma ait tüm mesajları kronolojik sırayla getirir."""
    return Message.objects.filter(session_id=session_id).order_by("created_at")