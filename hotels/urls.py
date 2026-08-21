# hotels/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CannedResponseViewSet

router = DefaultRouter()
router.register(r'canned-responses', CannedResponseViewSet, basename='canned-responses')

urlpatterns = [
    path('api/v1/hotels/', include(router.urls)),
]