from django.urls import path

from .views import AdminAnalyticsView, BuyerAnalyticsView, FarmerAnalyticsView

urlpatterns = [
    path('farmer/', FarmerAnalyticsView.as_view(), name='analytics-farmer'),
    path('buyer/', BuyerAnalyticsView.as_view(), name='analytics-buyer'),
    path('admin/', AdminAnalyticsView.as_view(), name='analytics-admin'),
]
