from rest_framework import serializers

from .models import Auction, AuctionBid


class AuctionBidSerializer(serializers.ModelSerializer):
    bidder_name = serializers.CharField(source='bidder.full_name', read_only=True)

    class Meta:
        model = AuctionBid
        fields = ['id', 'auction', 'bidder', 'bidder_name', 'amount_inr', 'is_winning', 'created_at']


class AuctionSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    farmer_name = serializers.CharField(source='farmer.farm_display_name', read_only=True)
    winner_name = serializers.CharField(source='current_winner.full_name', read_only=True, default='')
    bid_count = serializers.IntegerField(source='bids.count', read_only=True)

    class Meta:
        model = Auction
        fields = [
            'id', 'farmer', 'farmer_name', 'product', 'product_name', 'title',
            'quantity', 'unit', 'starting_price_inr', 'minimum_increment_inr',
            'current_highest_bid_inr', 'current_winner', 'winner_name',
            'start_time', 'end_time', 'status', 'winning_order_id',
            'bid_count', 'created_at',
        ]
        read_only_fields = [
            'farmer', 'current_highest_bid_inr', 'current_winner',
            'status', 'winning_order_id',
        ]
