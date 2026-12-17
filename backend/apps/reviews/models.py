from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.core.models import TimestampedModel
from apps.farmers.models import FarmerProfile
from apps.orders.models import Order
from apps.products.models import Product


class Review(TimestampedModel):
    class ModerationStatus(models.TextChoices):
        PUBLISHED = 'PUBLISHED', 'Published'
        FLAGGED = 'FLAGGED', 'Flagged'
        HIDDEN = 'HIDDEN', 'Hidden'

    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='reviews')
    farmer = models.ForeignKey(FarmerProfile, on_delete=models.CASCADE, related_name='reviews')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    farmer_rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    product_rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    delivery_rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], default=5)
    comment = models.TextField(blank=True)
    is_verified_purchase = models.BooleanField(default=True)
    moderation_status = models.CharField(
        max_length=20, choices=ModerationStatus.choices, default=ModerationStatus.PUBLISHED
    )

    class Meta:
        db_table = 'f2m_reviews'
        unique_together = ('buyer', 'order', 'product')
        ordering = ['-created_at']
