from django.db import models

from apps.core.models import SoftDeleteModel, TimestampedModel
from apps.farmers.models import FarmerProfile


class FarmDetail(SoftDeleteModel):
    """Physical farm land, location, irrigation, and farming method details."""

    class FarmingMethod(models.TextChoices):
        ORGANIC = 'ORGANIC', 'Certified Organic'
        NATURAL = 'NATURAL', 'Zero-Budget Natural Farming'
        INTEGRATED = 'INTEGRATED', 'Integrated Pest Management'
        CONVENTIONAL = 'CONVENTIONAL', 'Conventional'

    class IrrigationType(models.TextChoices):
        DRIP = 'DRIP', 'Drip Irrigation'
        SPRINKLER = 'SPRINKLER', 'Sprinkler'
        CANAL = 'CANAL', 'Canal'
        BOREWELL = 'BOREWELL', 'Borewell'
        RAINFED = 'RAINFED', 'Rainfed'

    farmer = models.ForeignKey(FarmerProfile, on_delete=models.CASCADE, related_name='farms')
    farm_name = models.CharField(max_length=150)
    state = models.CharField(max_length=10, db_index=True)
    district = models.CharField(max_length=100, db_index=True)
    taluka = models.CharField(max_length=100, blank=True)
    village = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)
    survey_number = models.CharField(max_length=80, blank=True)
    total_acres = models.DecimalField(max_digits=8, decimal_places=2)
    irrigated_acres = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    irrigation_type = models.CharField(
        max_length=20, choices=IrrigationType.choices, default=IrrigationType.BOREWELL
    )
    soil_type = models.CharField(max_length=80, blank=True)
    farming_method = models.CharField(
        max_length=20, choices=FarmingMethod.choices, default=FarmingMethod.CONVENTIONAL
    )
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    is_primary = models.BooleanField(default=True)

    class Meta:
        db_table = 'f2m_farm_details'
        ordering = ['-is_primary', '-created_at']

    def __str__(self):
        return f'{self.farm_name} ({self.district}, {self.state})'


class CropHistory(TimestampedModel):
    """Historical crop cultivation records for a farm."""

    class Season(models.TextChoices):
        KHARIF = 'KHARIF', 'Kharif (Monsoon)'
        RABI = 'RABI', 'Rabi (Winter)'
        ZAID = 'ZAID', 'Zaid (Summer)'
        PERENNIAL = 'PERENNIAL', 'Perennial'

    farm = models.ForeignKey(FarmDetail, on_delete=models.CASCADE, related_name='crop_history')
    crop_name = models.CharField(max_length=120)
    variety = models.CharField(max_length=120, blank=True)
    season = models.CharField(max_length=20, choices=Season.choices)
    year = models.PositiveSmallIntegerField()
    yield_quantity = models.DecimalField(max_digits=12, decimal_places=2)
    yield_unit = models.CharField(max_length=20, default='quintal')
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_crop_history'
        ordering = ['-year', 'season']
