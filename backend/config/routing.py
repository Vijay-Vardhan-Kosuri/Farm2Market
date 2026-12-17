from django.urls import re_path

from apps.auctions.consumers import AuctionConsumer
from apps.notifications.consumers import NotificationConsumer

websocket_urlpatterns = [
    re_path(r'ws/auctions/(?P<auction_id>\d+)/$', AuctionConsumer.as_asgi()),
    re_path(r'ws/notifications/$', NotificationConsumer.as_asgi()),
]
