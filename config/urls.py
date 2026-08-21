# config/urls.py

from django.contrib import admin
from django.urls import path, include
from django.conf.urls.i18n import i18n_patterns

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('', include('hotels.urls')),
    path('', include('chats.urls')),
    path('i18n/', include('django.conf.urls.i18n')),
]

# Kurumsal Admin Başlıkları (Branding)
admin.site.site_header = "QR Hotel CRM | SuperAdmin"
admin.site.site_title = "QR Hotel CRM Portal"
admin.site.index_title = "Platform Yönetim Konsolu"