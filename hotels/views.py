# hotels/views.py

from typing import TYPE_CHECKING, Any, cast
from rest_framework import viewsets, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import SessionAuthentication
from .models import CannedResponse
from .serializers import CannedResponseSerializer

if TYPE_CHECKING:
    from accounts.models import Staff


class CsrfExemptSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request: Request) -> None:
        return


class CannedResponseViewSet(viewsets.ModelViewSet):
    """Hazır Mesaj Şablonları (Canned Responses) CRUD operasyonları."""
    serializer_class = CannedResponseSerializer
    authentication_classes = [CsrfExemptSessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self) -> Any:
        # Pylance tip denetimi için user nesnesini Staff olarak cast ediyoruz
        user = cast('Staff', self.request.user)
        hotel = getattr(user, 'hotel', None)
        if user.is_authenticated and hotel:
            return CannedResponse.objects.filter(hotel=hotel).order_by('-created_at')
        return CannedResponse.objects.none()

    def perform_create(self, serializer: Any) -> None:
        user = cast('Staff', self.request.user)
        hotel = getattr(user, 'hotel', None)
        serializer.save(hotel=hotel)