from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    # WebSocket endpoint for guests (Frontend connects using 'ws/chat/<uuid>/')
    re_path(
        r"^ws/chat/(?P<session_uuid>[0-9a-f-]+)/?$",
        consumers.GuestChatConsumer.as_asgi(),  # type: ignore[arg-type]
    ),
    # WebSocket endpoint for hotel staff
    re_path(
        r"^ws/chat/staff/?$",
        consumers.StaffChatConsumer.as_asgi(),  # type: ignore[arg-type]
    ),
]