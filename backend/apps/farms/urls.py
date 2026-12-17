from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CropHistoryViewSet, FarmDetailViewSet

router = DefaultRouter()
router.register('crop-history', CropHistoryViewSet, basename='crop-history')
router.register('', FarmDetailViewSet, basename='farms')

urlpatterns = [
    path('', include(router.urls)),
]
