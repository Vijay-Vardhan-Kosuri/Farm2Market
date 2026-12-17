from decimal import Decimal

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.products.models import Product

from .models import CartItem, ShoppingCart
from .serializers import ShoppingCartSerializer


class CartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart, _ = ShoppingCart.objects.get_or_create(user=request.user)
        return Response(ShoppingCartSerializer(cart).data)

    def delete(self, request):
        cart, _ = ShoppingCart.objects.get_or_create(user=request.user)
        cart.items.all().delete()
        return Response(ShoppingCartSerializer(cart).data)


class CartItemAddView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        cart, _ = ShoppingCart.objects.get_or_create(user=request.user)
        product = get_object_or_404(Product, pk=request.data.get('product_id'))
        qty = Decimal(str(request.data.get('quantity', '1')))
        if qty <= 0:
            return Response({'detail': 'Quantity must be positive.'}, status=status.HTTP_400_BAD_REQUEST)
        item, created = CartItem.objects.get_or_create(
            cart=cart, product=product, defaults={'quantity': qty}
        )
        if not created:
            item.quantity += qty
            item.save(update_fields=['quantity', 'updated_at'])
        return Response(ShoppingCartSerializer(cart).data, status=status.HTTP_201_CREATED)


class CartItemDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, item_id):
        cart, _ = ShoppingCart.objects.get_or_create(user=request.user)
        item = get_object_or_404(CartItem, pk=item_id, cart=cart)
        qty = Decimal(str(request.data.get('quantity', '1')))
        if qty <= 0:
            item.delete()
        else:
            item.quantity = qty
            item.save(update_fields=['quantity', 'updated_at'])
        return Response(ShoppingCartSerializer(cart).data)

    def delete(self, request, item_id):
        cart, _ = ShoppingCart.objects.get_or_create(user=request.user)
        item = get_object_or_404(CartItem, pk=item_id, cart=cart)
        item.delete()
        return Response(ShoppingCartSerializer(cart).data)
