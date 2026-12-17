from django.conf import settings
from django.db import models

from apps.core.constants import QUALITY_GRADES
from apps.core.models import TimestampedModel
from apps.core.validators import validate_image_file
from apps.farmers.models import FarmerProfile
from apps.inventory.models import HarvestBatch
from apps.products.models import Product


class QualityInspection(TimestampedModel):
    """Inspection request and assignment for agricultural produce."""

    class Status(models.TextChoices):
        REQUESTED = 'REQUESTED', 'Requested'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        PASSED = 'PASSED', 'Passed'
        FAILED = 'FAILED', 'Failed'

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='inspections')
    harvest_batch = models.ForeignKey(
        HarvestBatch, on_delete=models.SET_NULL, null=True, blank=True, related_name='inspections'
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='requested_inspections'
    )
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_inspections'
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED, db_index=True)
    scheduled_date = models.DateField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'f2m_quality_inspections'
        ordering = ['-created_at']


class QualityReport(TimestampedModel):
    """Detailed agricultural quality assessment submitted by a Quality Inspector."""

    inspection = models.OneToOneField(QualityInspection, on_delete=models.CASCADE, related_name='report')
    assigned_grade = models.CharField(max_length=20, choices=QUALITY_GRADES)
    moisture_percent = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    purity_percent = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    foreign_matter_percent = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    pesticide_residue_clear = models.BooleanField(default=True)
    remarks = models.TextField()
    evidence_photo = models.ImageField(
        upload_to='quality_evidence/', null=True, blank=True, validators=[validate_image_file]
    )
    evidence_url = models.URLField(blank=True)
    is_locked = models.BooleanField(default=True)

    class Meta:
        db_table = 'f2m_quality_reports'


class CertificationRecord(TimestampedModel):
    """Agricultural certifications (NPOP Organic, GI Tag, FSSAI, Agmark) linked to farmers/products."""

    farmer = models.ForeignKey(FarmerProfile, on_delete=models.CASCADE, related_name='certifications')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, related_name='certifications')
    certification_name = models.CharField(max_length=150)
    certificate_number = models.CharField(max_length=100, unique=True)
    issuing_authority = models.CharField(max_length=150)
    issued_date = models.DateField()
    valid_until = models.DateField(null=True, blank=True)
    document_url = models.URLField(blank=True)
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        db_table = 'f2m_certification_records'
        ordering = ['-issued_date']
