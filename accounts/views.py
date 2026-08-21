# accounts/views.py

from typing import Any, cast
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.db.models import QuerySet
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import SessionAuthentication

from .models import Staff
from .serializers import (
    StaffUserSerializer,
    StaffCreateSerializer,
    StaffPasswordResetSerializer,
)


class CsrfExemptSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request):
        return


class StaffManagementViewSet(viewsets.ModelViewSet):
    """
    Otel Müdürü (ADMIN) veya aktif bir otele atanmış SUPERUSER için 
    yalnızca otele ait personelleri listeleme, ekleme ve şifre sıfırlama ViewSet'i.
    """
    authentication_classes = [CsrfExemptSessionAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Staff.objects.all()

    def get_queryset(self) -> QuerySet[Staff]:
        user = cast(Staff, self.request.user)
        if not user.is_authenticated:
            return Staff.objects.none()

        # 1. Kullanıcının bağlı olduğu bir otel varsa (Superuser veya Admin fark etmeksizin)
        # SADECE o otelin personellerini getir ve platform seviyesindeki süper yöneticileri filtrele
        if user.hotel:
            return (
                Staff.objects.filter(hotel=user.hotel, is_superuser=False)
                .exclude(role=Staff.Role.SUPERADMIN)
                .order_by('-date_joined')
            )

        # 2. Kullanıcı Superuser olup henüz hiçbir otele bağlanmamışsa tüm personelleri listele
        if user.is_superuser:
            return Staff.objects.filter(is_superuser=False).order_by('-date_joined')

        return Staff.objects.none()

    def get_serializer_class(self):
        if self.action == 'create':
            return StaffCreateSerializer
        elif self.action == 'reset_password':
            return StaffPasswordResetSerializer
        return StaffUserSerializer

    def create(self, request, *args, **kwargs):
        user = cast(Staff, request.user)
        if not (user.is_superuser or getattr(user, 'role', None) == Staff.Role.ADMIN):
            return Response({"error": "Personel ekleme yetkiniz yok."}, status=status.HTTP_403_FORBIDDEN)
        
        if not user.hotel:
            return Response(
                {"error": "Personel eklemek için kullanıcınızın bir otele atanmış olması gerekmektedir."},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        return super().create(request, *args, **kwargs)

    @action(detail=True, methods=['post'], url_path='reset-password')
    def reset_password(self, request, pk=None):
        staff_member = self.get_object()
        user = cast(Staff, request.user)

        if staff_member.is_superuser and not user.is_superuser:
            return Response({"error": "Süper yönetici şifresini değiştiremezsiniz."}, status=status.HTTP_403_FORBIDDEN)

        serializer = StaffPasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_password = serializer.validated_data['new_password']
        staff_member.set_password(new_password)
        staff_member.save(update_fields=['password'])

        return Response({"detail": f"{staff_member.username} kullanıcısının şifresi başarıyla güncellendi."}, status=status.HTTP_200_OK)


def staff_logout_view(request):
    """Personel güvenli çıkış görünümü."""
    logout(request)
    return redirect('/admin/login/')