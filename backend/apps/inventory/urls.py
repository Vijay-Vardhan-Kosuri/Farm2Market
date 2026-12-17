from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import HarvestBatchViewSet, InventoryViewSet

router = DefaultRouter()
router.register('batches', HarvestBatchViewSet, basename='harvest-batches')
router.register('', InventoryViewSet, basename='inventory')

urlpatterns = [
    path('', include(router.urls)),
]
