from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.core.models import TimestampedModel
from apps.core.validators import validate_positive_decimal
from apps.products.models import Product


class ShoppingCart(TimestampedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='shopping_cart'
    )

    class Meta:
        db_table = 'f2m_shopping_carts'

    def subtotal(self) -> Decimal:
        return sum((item.line_total for item in self.items.select_related('product').all()), Decimal('0.00'))


class CartItem(TimestampedModel):
    cart = models.ForeignKey(ShoppingCart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[validate_positive_decimal]
    )

    class Meta:
        db_table = 'f2m_cart_items'
        unique_together = ('cart', 'product')

    @property
    def line_total(self) -> Decimal:
        return (self.product.price_inr * self.quantity).quantize(Decimal('0.01'))
