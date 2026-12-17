from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CategoryViewSet,
    ProductViewSet,
    RecentlyViewedViewSet,
    SavedProductViewSet,
)

router = DefaultRouter()
router.register('categories', CategoryViewSet, basename='product-categories')
router.register('saved', SavedProductViewSet, basename='saved-products')
router.register('recently-viewed', RecentlyViewedViewSet, basename='recently-viewed-products')
router.register('', ProductViewSet, basename='products')

urlpatterns = [
    path('', include(router.urls)),
]
