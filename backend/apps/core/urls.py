from django.urls import path

from .views import health_check, marketplace_metadata

urlpatterns = [
    path('health/', health_check, name='health-check'),
    path('metadata/', marketplace_metadata, name='marketplace-metadata'),
]
