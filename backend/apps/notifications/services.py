from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.conf import settings

from .models import Notification


def create_notification(*, user, title: str, message: str, category: str = 'GENERAL', reference_id: str = ''):
    if not user:
        return None
    notif = Notification.objects.create(
        user=user,
        title=title[:180],
        message=message,
        category=category,
        reference_id=str(reference_id),
    )
    if not getattr(settings, 'ENABLE_REALTIME_BROADCAST', True):
        return notif
    try:
        channel_layer = get_channel_layer()
        if channel_layer:
            async_to_sync(channel_layer.group_send)(
                f'user_{user.id}',
                {
                    'type': 'send_notification',
                    'payload': {
                        'id': notif.id,
                        'title': notif.title,
                        'message': notif.message,
                        'category': notif.category,
                        'reference_id': notif.reference_id,
                        'created_at': notif.created_at.isoformat(),
                    },
                },
            )
    except Exception:
        pass
    return notif
