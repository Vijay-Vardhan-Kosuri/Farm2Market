from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CommissionConfigViewSet, ReconciliationViewSet, SettlementViewSet

router = DefaultRouter()
router.register('commissions', CommissionConfigViewSet, basename='commissions')
router.register('reconciliations', ReconciliationViewSet, basename='reconciliations')
router.register('', SettlementViewSet, basename='settlements')

urlpatterns = [
    path('', include(router.urls)),
]
