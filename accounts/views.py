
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
    ViewSet for listing staff members, creating accounts, and resetting passwords.
    Accessible to Hotel Administrators (ADMIN) and superusers assigned to an active hotel.
    """
    authentication_classes = [CsrfExemptSessionAuthentication]
    permission_classes = [IsAuthenticated]
    queryset = Staff.objects.all()

    def get_queryset(self) -> QuerySet[Staff]:
        user = cast(Staff, self.request.user)
        if not user.is_authenticated:
            return Staff.objects.none()

        # 1. If the user is assigned to a hotel (regardless of whether they are a superuser or an admin),
        # retrieve ONLY staff members belonging to that hotel and exclude platform-level super administrators.
        if user.hotel:
            return (
                Staff.objects.filter(hotel=user.hotel, is_superuser=False)
                .exclude(role=Staff.Role.SUPERADMIN)
                .order_by('-date_joined')
            )

        # 2. If the user is a superuser who is not assigned to any hotel, list all staff members.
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
            return Response({"error": "You do not have permission to add staff members."}, status=status.HTTP_403_FORBIDDEN)
        
        if not user.hotel:
            return Response(
                {"error": "Your account must be assigned to a hotel before you can add staff members."},
                status=status.HTTP_400_BAD_REQUEST
            )
            
        return super().create(request, *args, **kwargs)

    @action(detail=True, methods=['post'], url_path='reset-password')
    def reset_password(self, request, pk=None):
        staff_member = self.get_object()
        user = cast(Staff, request.user)

        if staff_member.is_superuser and not user.is_superuser:
            return Response({"error": "You do not have permission to change a superuser's password."}, status=status.HTTP_403_FORBIDDEN)

        serializer = StaffPasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_password = serializer.validated_data['new_password']
        staff_member.set_password(new_password)
        staff_member.save(update_fields=['password'])

        return Response({"detail": f"Password for user '{staff_member.username}' has been successfully updated."}, status=status.HTTP_200_OK)


def staff_logout_view(request):
    """Secure logout view for staff members."""
    logout(request)
    return redirect('/admin/login/')
