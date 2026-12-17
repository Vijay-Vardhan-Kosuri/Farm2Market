from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AuditLogViewSet, SecurityEventViewSet

router = DefaultRouter()
router.register('logs', AuditLogViewSet, basename='audit-logs')
router.register('security-events', SecurityEventViewSet, basename='security-events')

urlpatterns = [
    path('', include(router.urls)),
]
