import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')

app = Celery('farm2market')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    'close-expired-auctions-every-minute': {
        'task': 'apps.auctions.tasks.close_expired_auctions',
        'schedule': 60.0,
    },
    'check-low-stock-alerts-hourly': {
        'task': 'apps.inventory.tasks.check_low_stock_alerts',
        'schedule': crontab(minute=0),
    },
    'expire-stale-bids-daily': {
        'task': 'apps.bidding.tasks.expire_stale_bids',
        'schedule': crontab(hour=1, minute=0),
    },
}
