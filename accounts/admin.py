
# accounts/admin.py
# Django Admin Panel and Staff Authorization Controls

from typing import Any, Optional
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from .models import Staff


class StaffCreationForm(UserCreationForm):
    """Form that securely hashes passwords when creating new staff accounts through the admin panel."""
    class Meta(UserCreationForm.Meta):
        model = Staff
        fields = ('username', 'email', 'hotel', 'role')

    def save(self, commit: bool = True) -> Staff:
        user: Staff = super().save(commit=False)
        user.is_staff = True
        if commit:
            user.save()
        return user


class StaffChangeForm(UserChangeForm):
    """Form for updating the information of existing staff members."""
    class Meta(UserChangeForm.Meta):
        model = Staff
        fields = '__all__'


# ============================================================
# ADMIN PANEL ACCESS CONTROL AND DASHBOARD REDIRECTION
# ============================================================
original_admin_index = admin.site.index

def custom_admin_index(
    request: HttpRequest, 
    extra_context: Optional[dict[str, Any]] = None
) -> HttpResponse:
    """
    Redirects standard staff members (Front Desk, Guest Relations)
    directly to the dashboard when they attempt to access the admin panel's homepage.
    Superusers retain access to the admin dashboard.
    """
    if request.user.is_authenticated:
        is_super = request.user.is_superuser or getattr(request.user, 'role', None) == Staff.Role.SUPERADMIN
        if not is_super:
            return redirect('/chats/staff/cockpit/')
    
    return original_admin_index(request, extra_context)

setattr(admin.site, 'index', custom_admin_index)


@admin.register(Staff)
class StaffAdmin(UserAdmin):
    form = StaffChangeForm
    add_form = StaffCreationForm
    
    list_display = ('username', 'email', 'hotel', 'role', 'is_staff', 'is_superuser')
    list_filter = ('role', 'hotel', 'is_staff', 'is_superuser')
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Information', {'fields': ('first_name', 'last_name', 'email')}),
        ('Hotel Information', {'fields': ('hotel', 'role')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )

    # password_1 and password_2 were corrected to password1 and password2
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'hotel', 'role', 'password1', 'password2'),
        }),
    )
