from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import BidViewSet, ProcurementRequestViewSet

router = DefaultRouter()
router.register('procurement-requests', ProcurementRequestViewSet, basename='procurement-requests')
router.register('', BidViewSet, basename='bids')

urlpatterns = [
    path('', include(router.urls)),
]
