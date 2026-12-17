from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    FarmerDocumentViewSet,
    FarmerOwnProfileView,
    FarmerVerificationViewSet,
    PublicFarmerDirectoryViewSet,
)

router = DefaultRouter()
router.register('directory', PublicFarmerDirectoryViewSet, basename='farmers-directory')
router.register('documents', FarmerDocumentViewSet, basename='farmer-documents')
router.register('verification', FarmerVerificationViewSet, basename='farmer-verification')

urlpatterns = [
    path('profile/', FarmerOwnProfileView.as_view(), name='farmer-own-profile'),
    path('', include(router.urls)),
]
