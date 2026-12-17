from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.core.constants import MEASUREMENT_UNITS, QUALITY_GRADES
from apps.core.models import SoftDeleteModel, TimestampedModel
from apps.core.validators import validate_image_file, validate_positive_decimal
from apps.farmers.models import FarmerProfile
from apps.farms.models import FarmDetail


class Category(TimestampedModel):
    """Agricultural produce category (e.g., Cereals and Grains, Vegetables, Spices)."""

    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, db_index=True)
    description = models.TextField(blank=True)
    parent = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True, related_name='subcategories'
    )
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = 'f2m_categories'
        ordering = ['display_order', 'name']
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class Product(SoftDeleteModel):
    """Core agricultural product listed by a verified farmer."""

    class ApprovalStatus(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        PENDING_INSPECTION = 'PENDING_INSPECTION', 'Pending Inspection'
        PENDING_APPROVAL = 'PENDING_APPROVAL', 'Pending Approval'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    farmer = models.ForeignKey(FarmerProfile, on_delete=models.CASCADE, related_name='products')
    farm = models.ForeignKey(FarmDetail, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    name = models.CharField(max_length=180, db_index=True)
    slug = models.SlugField(max_length=220, unique=True, db_index=True)
    variety = models.CharField(max_length=120, blank=True)
    description = models.TextField()
    unit = models.CharField(max_length=20, choices=MEASUREMENT_UNITS, default='kg')
    price_inr = models.DecimalField(max_digits=12, decimal_places=2, validators=[validate_positive_decimal])
    minimum_order_quantity = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal('1.00'), validators=[validate_positive_decimal]
    )
    harvest_date = models.DateField(null=True, blank=True)
    availability_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    freshness_info = models.CharField(max_length=150, blank=True)
    quality_grade = models.CharField(max_length=20, choices=QUALITY_GRADES, default='A')
    certification_info = models.CharField(max_length=255, blank=True)
    origin_state = models.CharField(max_length=10, db_index=True)
    origin_district = models.CharField(max_length=100, db_index=True)
    is_organic = models.BooleanField(default=False, db_index=True)
    is_negotiable = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    approval_status = models.CharField(
        max_length=25,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.PENDING_APPROVAL,
        db_index=True,
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_products',
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_products'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category', 'approval_status']),
            models.Index(fields=['origin_state', 'origin_district']),
            models.Index(fields=['price_inr']),
        ]

    def __str__(self):
        return f'{self.name} ({self.variety or "Standard"}) - {self.farmer.farm_display_name}'


class ProductImage(TimestampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/', null=True, blank=True, validators=[validate_image_file])
    image_url = models.URLField(blank=True)
    alt_text = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = 'f2m_product_images'
        ordering = ['-is_primary', 'display_order']


class ProductVariant(TimestampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    label = models.CharField(max_length=100)
    sku = models.CharField(max_length=80, unique=True)
    pack_size = models.DecimalField(max_digits=10, decimal_places=2)
    price_inr = models.DecimalField(max_digits=12, decimal_places=2)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'f2m_product_variants'


class ProductListing(TimestampedModel):
    class ListingType(models.TextChoices):
        FIXED_PRICE = 'FIXED_PRICE', 'Fixed Price'
        NEGOTIABLE = 'NEGOTIABLE', 'Negotiable / Direct Bid'
        AUCTION = 'AUCTION', 'Competitive Auction'

    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='listing')
    listing_type = models.CharField(max_length=20, choices=ListingType.choices, default=ListingType.NEGOTIABLE)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'f2m_product_listings'


class SavedProduct(TimestampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='saved_products')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='saved_by')

    class Meta:
        db_table = 'f2m_saved_products'
        unique_together = ('user', 'product')


class RecentlyViewedProduct(TimestampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recently_viewed')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'f2m_recently_viewed_products'
        unique_together = ('user', 'product')
        ordering = ['-viewed_at']
