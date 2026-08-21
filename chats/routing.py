from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    # Misafirler için WebSocket URL'i (Frontend 'ws/chat/<uuid>/' olarak bağlanıyor)
    re_path(
        r"^ws/chat/(?P<session_uuid>[0-9a-f-]+)/?$",
        consumers.GuestChatConsumer.as_asgi(),  # type: ignore[arg-type]
    ),
    # Otel Personeli için WebSocket URL'i
    re_path(
        r"^ws/chat/staff/?$",
        consumers.StaffChatConsumer.as_asgi(),  # type: ignore[arg-type]
    ),
]