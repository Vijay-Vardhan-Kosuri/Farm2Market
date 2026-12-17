from decimal import Decimal

from django.utils.text import slugify
from rest_framework import serializers

from apps.inventory.services import add_stock, get_or_create_inventory

from .models import (
    Category,
    Product,
    ProductImage,
    ProductListing,
    ProductVariant,
    RecentlyViewedProduct,
    SavedProduct,
)


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'parent', 'is_active', 'display_order']


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'image_url', 'alt_text', 'is_primary', 'display_order']


class ProductVariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = ['id', 'label', 'sku', 'pack_size', 'price_inr', 'is_active']


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_slug = serializers.CharField(source='category.slug', read_only=True)
    farmer_name = serializers.CharField(source='farmer.farm_display_name', read_only=True)
    farmer_rating = serializers.DecimalField(
        source='farmer.rating_avg', max_digits=3, decimal_places=2, read_only=True
    )
    available_quantity = serializers.SerializerMethodField()
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    initial_stock = serializers.DecimalField(
        max_digits=12, decimal_places=2, write_only=True, required=False, default=Decimal('0.00')
    )
    image_urls = serializers.ListField(
        child=serializers.URLField(), write_only=True, required=False, default=list
    )

    class Meta:
        model = Product
        fields = [
            'id', 'farmer', 'farmer_name', 'farmer_rating', 'farm', 'category',
            'category_name', 'category_slug', 'name', 'slug', 'variety', 'description',
            'unit', 'price_inr', 'minimum_order_quantity', 'harvest_date',
            'availability_date', 'expiry_date', 'freshness_info', 'quality_grade',
            'certification_info', 'origin_state', 'origin_district', 'is_organic',
            'is_negotiable', 'is_featured', 'approval_status', 'approved_at',
            'rejection_reason', 'available_quantity', 'images', 'variants',
            'initial_stock', 'image_urls', 'created_at',
        ]
        read_only_fields = ['farmer', 'slug', 'approval_status', 'approved_at', 'rejection_reason']

    def get_available_quantity(self, obj):
        inv = getattr(obj, 'inventory', None)
        return str(inv.available_quantity) if inv else '0.00'

    def create(self, validated_data):
        initial_stock = validated_data.pop('initial_stock', Decimal('0.00'))
        image_urls = validated_data.pop('image_urls', [])
        base_slug = slugify(f"{validated_data['name']}-{validated_data.get('variety', '')}".strip('-'))
        slug = base_slug
        counter = 1
        while Product.all_objects.filter(slug=slug).exists():
            slug = f'{base_slug}-{counter}'
            counter += 1
        validated_data['slug'] = slug

        product = super().create(validated_data)
        ProductListing.objects.get_or_create(product=product)
        get_or_create_inventory(product)
        if initial_stock and initial_stock > 0:
            add_stock(
                product=product,
                quantity=initial_stock,
                actor=product.farmer.user,
                notes='Initial product listing stock',
            )
            product.refresh_from_db()
            if hasattr(product, '_state') and 'inventory' in product._state.fields_cache:
                del product._state.fields_cache['inventory']
        for idx, url in enumerate(image_urls):
            ProductImage.objects.create(
                product=product,
                image_url=url,
                alt_text=product.name,
                is_primary=(idx == 0),
                display_order=idx,
            )
        return product


class SavedProductSerializer(serializers.ModelSerializer):
    product_detail = ProductSerializer(source='product', read_only=True)

    class Meta:
        model = SavedProduct
        fields = ['id', 'product', 'product_detail', 'created_at']


class RecentlyViewedProductSerializer(serializers.ModelSerializer):
    product_detail = ProductSerializer(source='product', read_only=True)

    class Meta:
        model = RecentlyViewedProduct
        fields = ['id', 'product', 'product_detail', 'viewed_at']
