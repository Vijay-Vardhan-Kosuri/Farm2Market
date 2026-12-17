from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    AdminUserViewSet,
    LoginView,
    LogoutView,
    MeView,
    MyLoginHistoryView,
    MySessionsView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    RegisterView,
    VerifyEmailView,
)

router = DefaultRouter()
router.register('users', AdminUserViewSet, basename='admin-users')

urlpatterns = [
    path('register/', RegisterView.as_view(), name='auth-register'),
    path('login/', LoginView.as_view(), name='auth-login'),
    path('refresh/', TokenRefreshView.as_view(), name='auth-refresh'),
    path('logout/', LogoutView.as_view(), name='auth-logout'),
    path('verify-email/', VerifyEmailView.as_view(), name='auth-verify-email'),
    path('password-reset/request/', PasswordResetRequestView.as_view(), name='auth-password-reset-request'),
    path('password-reset/confirm/', PasswordResetConfirmView.as_view(), name='auth-password-reset-confirm'),
    path('me/', MeView.as_view(), name='auth-me'),
    path('login-history/', MyLoginHistoryView.as_view(), name='auth-login-history'),
    path('sessions/', MySessionsView.as_view(), name='auth-sessions'),
    path('', include(router.urls)),
]
