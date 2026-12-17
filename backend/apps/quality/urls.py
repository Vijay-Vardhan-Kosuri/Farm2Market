from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CertificationRecordViewSet, QualityInspectionViewSet

router = DefaultRouter()
router.register('inspections', QualityInspectionViewSet, basename='quality-inspections')
router.register('certifications', CertificationRecordViewSet, basename='quality-certifications')

urlpatterns = [
    path('', include(router.urls)),
]
