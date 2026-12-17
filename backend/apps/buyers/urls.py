from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BusinessAddressViewSet,
    BusinessProfileUpsertView,
    BuyerOwnProfileView,
    BuyerVerificationViewSet,
)

router = DefaultRouter()
router.register('addresses', BusinessAddressViewSet, basename='buyer-addresses')
router.register('verification', BuyerVerificationViewSet, basename='buyer-verification')

urlpatterns = [
    path('profile/', BuyerOwnProfileView.as_view(), name='buyer-own-profile'),
    path('business/', BusinessProfileUpsertView.as_view(), name='buyer-business-profile'),
    path('', include(router.urls)),
]
