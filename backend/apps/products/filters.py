import django_filters

from .models import Product


class ProductFilter(django_filters.FilterSet):
    min_price = django_filters.NumberFilter(field_name='price_inr', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price_inr', lookup_expr='lte')
    min_quantity = django_filters.NumberFilter(field_name='inventory__total_quantity', lookup_expr='gte')
    category = django_filters.CharFilter(field_name='category__slug', lookup_expr='iexact')
    state = django_filters.CharFilter(field_name='origin_state', lookup_expr='iexact')
    district = django_filters.CharFilter(field_name='origin_district', lookup_expr='icontains')
    quality_grade = django_filters.CharFilter(field_name='quality_grade', lookup_expr='iexact')
    is_organic = django_filters.BooleanFilter(field_name='is_organic')

    class Meta:
        model = Product
        fields = [
            'category', 'state', 'district', 'quality_grade',
            'is_organic', 'is_negotiable', 'approval_status', 'farmer',
        ]
