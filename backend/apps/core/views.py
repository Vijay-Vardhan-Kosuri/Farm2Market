from django.db import connection
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.core.constants import INDIAN_STATES, MEASUREMENT_UNITS, QUALITY_GRADES


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """Health check endpoint verifying database connectivity."""
    db_ok = True
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
    except Exception:
        db_ok = False
    return Response({
        'status': 'healthy' if db_ok else 'degraded',
        'database': 'connected' if db_ok else 'disconnected',
        'currency': 'INR',
        'service': 'Farm2Market API v1',
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def marketplace_metadata(request):
    """Return Indian states, measurement units, and quality grades."""
    return Response({
        'states': [{'code': code, 'name': name} for code, name in INDIAN_STATES],
        'units': [{'code': code, 'label': label} for code, label in MEASUREMENT_UNITS],
        'quality_grades': [{'code': code, 'label': label} for code, label in QUALITY_GRADES],
        'currency': 'INR',
    })
