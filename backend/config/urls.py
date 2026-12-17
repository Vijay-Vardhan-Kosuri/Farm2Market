from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

api_v1_patterns = [
    path('auth/', include('apps.accounts.urls')),
    path('rbac/', include('apps.rbac.urls')),
    path('farmers/', include('apps.farmers.urls')),
    path('farms/', include('apps.farms.urls')),
    path('buyers/', include('apps.buyers.urls')),
    path('products/', include('apps.products.urls')),
    path('inventory/', include('apps.inventory.urls')),
    path('bids/', include('apps.bidding.urls')),
    path('auctions/', include('apps.auctions.urls')),
    path('cart/', include('apps.carts.urls')),
    path('orders/', include('apps.orders.urls')),
    path('payments/', include('apps.payments.urls')),
    path('settlements/', include('apps.settlements.urls')),
    path('shipments/', include('apps.logistics.urls')),
    path('quality/', include('apps.quality.urls')),
    path('notifications/', include('apps.notifications.urls')),
    path('reviews/', include('apps.reviews.urls')),
    path('support/', include('apps.support.urls')),
    path('disputes/', include('apps.disputes.urls')),
    path('analytics/', include('apps.analytics.urls')),
    path('audit/', include('apps.audit.urls')),
    path('core/', include('apps.core.urls')),
]

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include(api_v1_patterns)),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
