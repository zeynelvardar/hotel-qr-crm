# accounts/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import StaffManagementViewSet, staff_logout_view

router = DefaultRouter()
router.register(r'management', StaffManagementViewSet, basename='staff-management')

urlpatterns = [
    path('logout/', staff_logout_view, name='staff_logout'),
    path('api/v1/accounts/', include(router.urls)),
]