# ===================================================================================================
# DJANGO REST FRAMEWORK - MULTI-TENANT (ÇOKLU KİRACILI) GUEST RELATIONS CRM VİEWS YAPISI
# ===================================================================================================

from datetime import datetime, time
from typing import TYPE_CHECKING, Any, Union
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import AnonymousUser, AbstractBaseUser
from django.shortcuts import render
from django.db.models import Prefetch, Q, Count
from django.db.models.query import QuerySet
from rest_framework import status, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.views.decorators.cache import never_cache

from .utils import generate_guest_qr_token
from .models import ChatSession, Message, Tag
from .serializers import (
    ChatSessionSerializer,
    SessionUpdateSerializer,
    MessageSerializer,
    TagSerializer,
)

if TYPE_CHECKING:
    from django.contrib.auth import get_user_model
    User = get_user_model()
else:
    User = Union[AbstractBaseUser, AnonymousUser]


class CsrfExemptSessionAuthentication(SessionAuthentication):
    """
    SPA / Cockpit Fetch isteklerinde CSRF token uyuşmazlığı nedeniyle oluşan 
    403 Forbidden hatalarını önleyen, ancak oturum kimlik doğrulamasını (Session) 
    tam olarak koruyan özel Authentication sınıfı.
    """
    def enforce_csrf(self, request: Request) -> None:
        return


class BaseMultiTenantViewSet(viewsets.ModelViewSet):
    """Çoklu kiracılı mimaride veri izolasyonu sağlayan ve kimlik doğrulaması zorunlu kılan taban ViewSet sınıfı."""
    queryset: QuerySet[Any]
    hotel_lookup_field: str = 'hotel'
    authentication_classes = [CsrfExemptSessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self) -> QuerySet[Any]:
        user = self.request.user
        hotel = getattr(user, 'hotel', None)
        
        if user.is_authenticated and hotel:
            filter_kwargs = {self.hotel_lookup_field: hotel}
            return self.queryset.filter(**filter_kwargs)

        return self.queryset.none()

    def perform_create(self, serializer: Any) -> None:
        hotel = getattr(self.request.user, 'hotel', None)
        serializer.save(hotel=hotel)


class ChatSessionViewSet(BaseMultiTenantViewSet):
    """Sohbet oturumu işlemlerini yöneten ve taban sınıftan türeyen ViewSet sınıfı."""
    queryset = ChatSession.objects.all()
    serializer_class = ChatSessionSerializer

    def get_serializer_class(self) -> Any:
        if self.action in ['update', 'partial_update', 'assign_meta']:
            return SessionUpdateSerializer
        return super().get_serializer_class()

    def _check_and_auto_archive_expired_sessions(self, base_queryset: QuerySet[ChatSession]) -> None:
        now = timezone.now()
        today = now.date()
        current_time = now.time()

        date_condition = Q(check_out_date__lt=today)
        if current_time >= time(12, 0, 0):
            date_condition |= Q(check_out_date=today)

        expired_query = base_queryset.filter(
            status=ChatSession.Status.ACTIVE,
            check_out_date__isnull=False
        ).filter(date_condition)

        if expired_query.exists():
            expired_query.update(status=ChatSession.Status.ARCHIVED, updated_at=now)

    def get_queryset(self) -> QuerySet[Any]:
        queryset = super().get_queryset()

        self._check_and_auto_archive_expired_sessions(queryset)

        last_messages = Message.objects.order_by("-created_at")

        # N+1 sorgusunu önleyerek okunmamış mesajları tek sorguda hesaplar
        return queryset.annotate(
            unread_count=Count(
                'messages',
                filter=Q(messages__sender_type='GUEST', messages__is_read=False, messages__is_deleted=False),
                distinct=True
            )
        ).prefetch_related(
            'tags',
            Prefetch(
                "messages",
                queryset=last_messages,
                to_attr="prefetched_last_message_list",
            )
        ).order_by('-updated_at', '-id')

    @action(detail=False, methods=['get'], url_path='guest-link')
    def get_guest_link(self, request: Request) -> Response:
        hotel = getattr(request.user, 'hotel', None)
        if not hotel:
            return Response(
                {"error": "Personelin bağlı olduğu bir otel bulunamadı."},
                status=status.HTTP_400_BAD_REQUEST
            )

        token = generate_guest_qr_token(hotel_id=hotel.id, room_number="")
        guest_url = request.build_absolute_uri(f"/chats/guest/?token={token}")

        return Response({
            'hotel_name': hotel.name,
            'token': token,
            'guest_url': guest_url
        }, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post', 'patch'], url_path='assign-meta')
    def assign_meta(self, request: Request, pk: Any = None) -> Response:
        session = self.get_object()

        serializer = self.get_serializer(session, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        response_serializer = ChatSessionSerializer(session, context={'request': request})
        return Response(response_serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='add-tag')
    def add_tag(self, request: Request, pk: Any = None) -> Response:
        session = self.get_object()
        tag_id = request.data.get('tag_id')

        if not tag_id:
            return Response(
                {"error": "tag_id parametresi zorunludur."},
                status=status.HTTP_400_BAD_REQUEST
            )

        hotel = getattr(request.user, 'hotel', None)

        try:
            tag = Tag.objects.get(id=tag_id, hotel=hotel)
            session.tags.add(tag)

            serializer = ChatSessionSerializer(session, context={'request': request})
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Tag.DoesNotExist:
            return Response(
                {"error": "Geçersiz veya yetkisiz etiket ID'si."},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=True, methods=['post'], url_path='archive') 
    def archive(self, request: Request, pk: Any = None) -> Response:
        session = self.get_object()
        target_status = request.data.get('status', 'ARCHIVED')
        
        if target_status not in ['ACTIVE', 'ARCHIVED']:
            target_status = 'ARCHIVED'

        session.status = target_status
        session.save(update_fields=['status', 'updated_at'])

        return Response({
            'detail': f'Oturum başarıyla {target_status.lower()} durumuna getirildi.',
            'status': session.status
        }, status=status.HTTP_200_OK)

    @action(
        detail=True,
        methods=['get'],
        url_path='messages',
        permission_classes=[],
        authentication_classes=[]
    )
    def messages(self, request: Request, pk: Any = None) -> Response:
        if not pk:
            return Response(
                {"error": "Session UUID zorunludur."},
                status=status.HTTP_400_BAD_REQUEST
            )

        messages = Message.objects.filter(session_id=pk).order_by('created_at')

        # Personel mesaj geçmişini açtığında misafir mesajları okundu olarak işaretlenir
        unread_guest_messages = messages.filter(sender_type='GUEST', is_read=False)
        if unread_guest_messages.exists():
            unread_guest_messages.update(is_read=True)

        serializer = MessageSerializer(messages, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class TagViewSet(BaseMultiTenantViewSet):
    """Etiketlerin CRUD operasyonlarını yöneten ve izolasyon sağlayan sınıf."""
    queryset = Tag.objects.all()
    serializer_class = TagSerializer


class MessageViewSet(BaseMultiTenantViewSet):
    """GR personelinin 10 dakika içinde mesaj düzenleme ve silme operasyonlarını yönetir."""
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    hotel_lookup_field = 'session__hotel'

    def update(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        instance: Message = self.get_object()

        if not instance.can_be_edited_or_deleted_by_staff():
            return Response(
                {"error": "Mesaj düzenlenemedi (10 dakika sınırı aşılmış olabilir)."},
                status=status.HTTP_403_FORBIDDEN
            )

        new_content = request.data.get('content_original') or request.data.get('content')
        if not new_content or not isinstance(new_content, str) or not new_content.strip():
            return Response({"error": "Geçerli bir mesaj içeriği girilmelidir."}, status=status.HTTP_400_BAD_REQUEST)

        cleaned_content = new_content.strip()
        if len(cleaned_content) > 2000:
            return Response({"error": "Mesaj 2000 karakterden uzun olamaz."}, status=status.HTTP_400_BAD_REQUEST)

        instance.content_original = cleaned_content
        instance.is_edited = True
        instance.edited_at = timezone.now()
        instance.save(update_fields=['content_original', 'is_edited', 'edited_at'])

        self._broadcast_message_event(instance, 'message_edited')

        serializer = self.get_serializer(instance)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def destroy(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        instance: Message = self.get_object()

        if not instance.can_be_edited_or_deleted_by_staff():
            return Response(
                {"error": "Mesaj silinemedi (10 dakika sınırı aşılmış olabilir)."},
                status=status.HTTP_403_FORBIDDEN
            )

        instance.is_deleted = True
        instance.save(update_fields=['is_deleted'])

        self._broadcast_message_event(instance, 'message_deleted')

        return Response({"detail": "Mesaj başarıyla silindi."}, status=status.HTTP_200_OK)

    def _broadcast_message_event(self, message_obj: Message, event_type: str) -> None:
        channel_layer = get_channel_layer()
        if not channel_layer:
            return

        payload = {
            'type': event_type,
            'message_id': str(message_obj.pk),
            'id': str(message_obj.pk),
            'session_uuid': str(message_obj.session.pk),
            'content': message_obj.content_original,
            'is_deleted': message_obj.is_deleted,
            'is_edited': message_obj.is_edited,
            'created_at': message_obj.created_at.isoformat() if message_obj.created_at else None
        }

        guest_group = f"session_{message_obj.session.pk}"
        staff_group = f"hotel_{message_obj.session.hotel.pk}_staff"

        async_to_sync(channel_layer.group_send)(guest_group, payload)
        async_to_sync(channel_layer.group_send)(staff_group, payload)


def guest_chat_view(request, session_uuid=None):
    token = request.GET.get('token', '')
    return render(request, 'guest_chat.html', {
        'session_uuid': session_uuid,
        'token': token
    })


@login_required
@never_cache
def staff_cockpit_view(request):
    """Personel kokpit arayüzü. @login_required ve @never_cache ile kesin güvenli ve önbelleksiz sunulur."""
    return render(request, 'staff_chat.html')