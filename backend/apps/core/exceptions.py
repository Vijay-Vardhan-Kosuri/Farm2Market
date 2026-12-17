import logging

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger('farm2market.security')


def custom_exception_handler(exc, context):
    """Return structured, consistent JSON error responses across all endpoints."""
    if isinstance(exc, DjangoValidationError):
        exc = APIException(detail=exc.messages if hasattr(exc, 'messages') else str(exc))
        exc.status_code = status.HTTP_400_BAD_REQUEST

    response = exception_handler(exc, context)

    if response is not None:
        error_payload = {
            'success': False,
            'status_code': response.status_code,
            'error': {
                'code': getattr(exc, 'default_code', 'error'),
                'message': _extract_message(response.data),
                'details': response.data,
            },
        }
        response.data = error_payload
        return response

    if isinstance(exc, IntegrityError):
        return Response(
            {
                'success': False,
                'status_code': status.HTTP_409_CONFLICT,
                'error': {
                    'code': 'integrity_error',
                    'message': 'A database conflict occurred. The record may already exist.',
                    'details': {},
                },
            },
            status=status.HTTP_409_CONFLICT,
        )

    return None


def _extract_message(data):
    if isinstance(data, dict):
        if 'detail' in data:
            return str(data['detail'])
        first_key = next(iter(data), None)
        if first_key:
            val = data[first_key]
            if isinstance(val, list) and val:
                return f'{first_key}: {val[0]}'
            return f'{first_key}: {val}'
    if isinstance(data, list) and data:
        return str(data[0])
    return 'An error occurred while processing your request.'
