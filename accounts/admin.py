# accounts/admin.py
# Django Admin paneli ve Personel Yetkilendirme Kontrolleri

from typing import Any, Optional
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from .models import Staff


class StaffCreationForm(UserCreationForm):
    """Admin panelinden yeni personel eklerken şifrenin güvenli hash'lenmesini sağlayan form."""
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
    """Mevcut personelin bilgilerini güncelleyen form."""
    class Meta(UserChangeForm.Meta):
        model = Staff
        fields = '__all__'


# ============================================================
# ADMİN PANELİ KORUMASI VE KOKPİT YÖNLENDİRMESİ
# ============================================================
original_admin_index = admin.site.index

def custom_admin_index(
    request: HttpRequest, 
    extra_context: Optional[dict[str, Any]] = None
) -> HttpResponse:
    """
    Süper yönetici haricindeki standart personeller (Resepsiyon, Misafir İlişkileri)
    admin paneli ana sayfasına erişmeye çalıştığında doğrudan kokpite yönlendirilir.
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
        ('Kişisel Bilgiler', {'fields': ('first_name', 'last_name', 'email')}),
        ('Otel Bilgileri', {'fields': ('hotel', 'role')}),
        ('Yetkiler', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Önemli Tarihler', {'fields': ('last_login', 'date_joined')}),
    )

    # password_1 ve password_2 -> password1 ve password2 olarak düzeltildi
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'hotel', 'role', 'password1', 'password2'),
        }),
    )