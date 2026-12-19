# chats/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ChatSessionViewSet,
    TagViewSet,
    MessageViewSet,
    guest_chat_view,
    guest_profile_update_view,
    staff_cockpit_view,
)

router = DefaultRouter()
router.register(r'sessions', ChatSessionViewSet, basename='chat-session')
router.register(r'tags', TagViewSet, basename='tag')
router.register(r'messages', MessageViewSet, basename='messages')

urlpatterns = [
    # REST API Rotaları
    path('api/v1/chats/', include(router.urls)),

    path(
        'api/v1/chats/sessions/<uuid:session_uuid>/guest-profile/',
        guest_profile_update_view,
        name='guest-session-profile',
    ),
    
    # Misafir Arayüzü Rotaları (UUID'li ve UUID'siz her iki erişimi de karşılar)
    path('chats/guest/', guest_chat_view, name='guest_chat_base'),
    path('chats/guest/<uuid:session_uuid>/', guest_chat_view, name='guest_chat_detail'),
    
    # Personel Kokpit Rotası
    path('chats/staff/cockpit/', staff_cockpit_view, name='staff_cockpit'),
]