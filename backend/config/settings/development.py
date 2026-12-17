import os

from .base import *

DEBUG = True

# Use `daphne config.asgi:application` for ASGI/WebSockets; avoid twisted import overhead on CLI commands
INSTALLED_APPS = [app for app in INSTALLED_APPS if app != 'daphne']

ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'testserver', '*']
CORS_ALLOW_ALL_ORIGINS = True

USE_SQLITE = os.environ.get('USE_SQLITE', 'True').lower() in ('true', '1', 'yes')

if USE_SQLITE:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }
else:
    import pymysql
    pymysql.install_as_MySQLdb()
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',
            'NAME': os.environ.get('DB_NAME', 'farm2market_db'),
            'USER': os.environ.get('DB_USER', 'farm2market_user'),
            'PASSWORD': os.environ.get('DB_PASSWORD', 'farm2market_pass'),
            'HOST': os.environ.get('DB_HOST', '127.0.0.1'),
            'PORT': os.environ.get('DB_PORT', '3306'),
            'OPTIONS': {
                'charset': 'utf8mb4',
                'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            },
        }
    }

USE_REDIS = os.environ.get('USE_REDIS', 'False').lower() in ('true', '1', 'yes')

if USE_REDIS:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.redis.RedisCache',
            'LOCATION': os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379/0'),
        }
    }
    CHANNEL_LAYERS = {
        'default': {
            'BACKEND': 'channels_redis.core.RedisChannelLayer',
            'CONFIG': {
                'hosts': [os.environ.get('REDIS_URL', 'redis://127.0.0.1:6379/0')],
            },
        }
    }
else:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'farm2market-dev',
        }
    }
    CHANNEL_LAYERS = {
        'default': {
            'BACKEND': 'channels.layers.InMemoryChannelLayer',
        }
    }
