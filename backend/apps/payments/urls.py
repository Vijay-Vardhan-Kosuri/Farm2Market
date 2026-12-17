from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PaymentViewSet, PaymentWebhookView, RefundViewSet

router = DefaultRouter()
router.register('refunds', RefundViewSet, basename='refunds')
router.register('', PaymentViewSet, basename='payments')

urlpatterns = [
    path('webhooks/', PaymentWebhookView.as_view(), name='payment-webhooks'),
    path('', include(router.urls)),
]
