from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PermissionViewSet, RoleViewSet, UserRoleViewSet

router = DefaultRouter()
router.register('roles', RoleViewSet, basename='rbac-roles')
router.register('permissions', PermissionViewSet, basename='rbac-permissions')
router.register('user-roles', UserRoleViewSet, basename='rbac-user-roles')

urlpatterns = [
    path('', include(router.urls)),
]
