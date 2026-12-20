"""
chats/views.py
HTTP request/response handling and authorization layer.
"""

from typing import Any

from django.core import signing
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models.query import QuerySet
from django.shortcuts import render, get_object_or_404  # Renders an HTML template with the provided context and returns an HttpResponse object
from django.views.decorators.cache import never_cache

from rest_framework import status, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.request import Request
from rest_framework.response import Response

from .models import ChatSession, Message, Tag
from .selectors import get_hotel_chat_sessions, get_session_messages
from .serializers import (
    ChatSessionSerializer,
    GuestProfileUpdateSerializer,
    MessageSerializer,
    MessageUpdateSerializer,
    SessionUpdateSerializer,
    TagSerializer,
)
from .services.chat_service import ChatService, MessageService
from .services.token_service import GuestTokenService


class CsrfExemptSessionAuthentication(SessionAuthentication):
    """
    Custom session authentication class that prevents 403 Forbidden errors
    caused by CSRF token mismatches in SPA / Cockpit fetch requests,
    while fully preserving session-based authentication.
    """

    def enforce_csrf(self, request: Request) -> None:
        return


class BaseMultiTenantViewSet(viewsets.ModelViewSet):
    """
    Base ViewSet class responsible for enforcing data isolation
    in a multi-tenant architecture.
    """

    queryset: QuerySet[Any]
    hotel_lookup_field: str = "hotel"
    authentication_classes = [CsrfExemptSessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self) -> QuerySet[Any]:
        user = self.request.user
        hotel = getattr(user, "hotel", None)

        if user.is_authenticated and hotel:
            return self.queryset.filter(**{self.hotel_lookup_field: hotel})

        return self.queryset.none()

    def perform_create(self, serializer: Any) -> None:
        """
        Assigns the authenticated user's hotel to the new record before saving.
        """
        hotel = getattr(self.request.user, "hotel", None)
        serializer.save(hotel=hotel)


class ChatSessionViewSet(BaseMultiTenantViewSet):
    """
    Lightweight ViewSet responsible for handling chat session HTTP endpoints.
    """

    queryset = ChatSession.objects.all()
    serializer_class = ChatSessionSerializer

    def get_serializer_class(self) -> Any:
        if self.action in ["update", "partial_update", "assign_meta"]:
            return SessionUpdateSerializer
        return super().get_serializer_class()

    def get_queryset(self) -> QuerySet[ChatSession]:
        hotel = getattr(self.request.user, "hotel", None)
        if not (self.request.user.is_authenticated and hotel):
            return ChatSession.objects.none()

        ChatService.archive_expired_sessions(hotel=hotel)
        return get_hotel_chat_sessions(hotel=hotel)

    """ACTION RPC ENDPOINTS"""

    @action(detail=False, methods=["get"], url_path="guest-link")
    def get_guest_link(self, request: Request) -> Response:
        hotel = getattr(request.user, "hotel", None)
        try:
            payload = ChatService.build_guest_qr_payload(
                hotel=hotel,
                base_url_builder=request.build_absolute_uri,
            )
            return Response(payload, status=status.HTTP_200_OK)
        except ValidationError as exc:
            return Response({"error": exc.message}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post", "patch"], url_path="assign-meta")
    def assign_meta(self, request: Request, pk: Any = None) -> Response:
        """Assigns tags and updates session metadata."""
        session = self.get_object()
        serializer = self.get_serializer(session, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        response_serializer = ChatSessionSerializer(session, context={"request": request})
        return Response(response_serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="add-tag")
    def add_tag(self, request: Request, pk: Any = None) -> Response:
        session = self.get_object()
        hotel = getattr(request.user, "hotel", None)

        try:
            updated_session = ChatService.add_tag_to_session(
                session=session,
                tag_id=request.data.get("tag_id"),
                hotel=hotel,
            )
        except ValidationError as exc:
            return Response({"error": exc.message}, status=status.HTTP_400_BAD_REQUEST)

        serializer = ChatSessionSerializer(updated_session, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="archive")
    def archive(self, request: Request, pk: Any = None) -> Response:
        session = self.get_object()
        updated_session = ChatService.change_session_status(
            session=session,
            target_status=request.data.get("status", ChatSession.Status.ARCHIVED),
        )

        return Response(
            {
                "detail": f"The session was successfully moved to the {updated_session.status.lower()} status.",
                "status": updated_session.status
            },
            status=status.HTTP_200_OK,
        )

    @action(
        detail=True,
        methods=["get"],
        url_path="messages",
        permission_classes=[],
        authentication_classes=[CsrfExemptSessionAuthentication],
    )
    def messages(self, request: Request, pk: Any = None) -> Response:
        if not pk:
            return Response(
                {"error": "A session UUID is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if request.user and request.user.is_authenticated:
            MessageService.mark_guest_messages_as_read(session_id=pk)

        messages_qs = get_session_messages(session_id=pk)
        serializer = MessageSerializer(messages_qs, many=True, context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)


class TagViewSet(BaseMultiTenantViewSet):
    """
    ViewSet responsible for tag CRUD operations while enforcing tenant isolation.
    """

    queryset = Tag.objects.all()
    serializer_class = TagSerializer


class MessageViewSet(BaseMultiTenantViewSet):
    """
    ViewSet responsible for handling staff message editing and deletion HTTP endpoints.
    """

    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    hotel_lookup_field = "session__hotel"

    def get_serializer_class(self) -> Any:
        if self.action in ["update", "partial_update"]:
            return MessageUpdateSerializer
        return super().get_serializer_class()

    def update(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        instance: Message = self.get_object()
        serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            updated_message = MessageService.edit_staff_message(
                message=instance,
                cleaned_content=serializer.validated_data["cleaned_content"],
            )
        except PermissionDenied as exc:
            return Response({"error": str(exc)}, status=status.HTTP_403_FORBIDDEN)

        output_serializer = MessageSerializer(updated_message, context={"request": request})
        return Response(output_serializer.data, status=status.HTTP_200_OK)

    def destroy(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        instance: Message = self.get_object()

        try:
            MessageService.delete_staff_message(message=instance)
        except PermissionDenied as exc:
            return Response({"error": str(exc)}, status=status.HTTP_403_FORBIDDEN)

        return Response({"detail": "Message deleted successfully."}, status=status.HTTP_200_OK)


def guest_chat_view(request, session_uuid=None):
    token = request.GET.get("token", "")
    return render(
        request,
        "guest_chat.html",
        {
            "session_uuid": session_uuid,
            "token": token,
        },
    )


@login_required
@never_cache
def staff_cockpit_view(request):
    """
    Renders the staff cockpit interface.

    The @login_required and @never_cache decorators ensure that the page
    is accessible only to authenticated users and is never served from cache.
    """
    return render(request, "staff_chat.html")


def _extract_guest_token(request: Request) -> str | None:
    """
    Extracts the guest authentication token from the request.

    Checks the request header, query parameters, and request body in that order.
    """
    header_token = request.headers.get("X-Guest-Token")
    if header_token:
        return header_token.strip()
    query_token = request.query_params.get("token")
    if query_token:
        return query_token.strip()
    body_token = request.data.get("token") if isinstance(request.data, dict) else None
    return body_token.strip() if isinstance(body_token, str) and body_token.strip() else None


@api_view(["PATCH", "POST"])
@permission_classes([AllowAny])
def guest_profile_update_view(request: Request, session_uuid) -> Response:
    """Updates the guest's name and, optionally, room number."""
    session = get_object_or_404(ChatSession, pk=session_uuid)

    token = _extract_guest_token(request)
    if not token:
        return Response(
            {"detail": "A guest session token is required."},
            status=status.HTTP_403_FORBIDDEN,
        )

    try:
        payload = GuestTokenService.decode_token(token)
    except signing.BadSignature:
        return Response(
            {"detail": "Invalid or expired session token."},
            status=status.HTTP_403_FORBIDDEN,
        )

    if str(payload.get("hotel_id")) != str(session.hotel_id):
        return Response(
            {"detail": "This token does not belong to the current hotel."},
            status=status.HTTP_403_FORBIDDEN,
        )

    if session.status == ChatSession.Status.ARCHIVED:
        return Response(
            {"detail": "Archived sessions cannot be updated."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    serializer = GuestProfileUpdateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    cleaned = serializer.validated_data

    room_touched = ("room_number" in request.data) or bool(cleaned.get("room_pending"))
    target_room = cleaned.get("cleaned_room_number") if room_touched else session.room_number

    guest_touched = "guest_name" in request.data
    target_guest_name = cleaned.get("guest_name") if guest_touched else session.guest_name

    updated_session = ChatService.update_guest_profile(
        session=session,
        guest_name=target_guest_name,
        room_number=target_room,
    )

    return Response(
        {
            "session_uuid": str(updated_session.pk),
            "guest_name": updated_session.guest_name,
            "room_number": updated_session.room_number,
            "status": updated_session.status,
        },
        status=status.HTTP_200_OK,
    )