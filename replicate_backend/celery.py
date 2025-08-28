"""
Celery configuration for replicate_backend project
"""
import os
from celery import Celery
from django.conf import settings

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'replicate_backend.settings')

app = Celery('replicate_backend')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Register custom transport for Upstash Redis in production
if hasattr(settings, 'IS_PRODUCTION') and settings.IS_PRODUCTION:
    try:
        from kombu.utils import symbol_by_name
        from kombu.transport import TRANSPORT_ALIASES
        from .upstash_broker import UpstashRedisTransport
        
        # Register the custom transport for broker
        TRANSPORT_ALIASES['upstash'] = 'replicate_backend.upstash_broker:UpstashRedisTransport'
        
        print("✅ Upstash Redis transport registered for message broker")
        print("📊 Using Django database for result backend")
        
    except ImportError as e:
        print(f"Warning: Could not import Upstash transport: {e}")
        print("Falling back to standard Redis configuration")
    except Exception as e:
        print(f"Warning: Could not register Upstash transport: {e}")
        print("Falling back to standard Redis configuration")

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

@app.task(bind=True)
def debug_task(self):
    """Debug task for testing Celery setup"""
    print(f'Request: {self.request!r}')
    return {'task_id': self.request.id, 'status': 'completed'}

# Production-specific worker configuration
if hasattr(settings, 'IS_PRODUCTION') and settings.IS_PRODUCTION:
    app.conf.update(
        task_routes={
            '*': {'queue': 'default'},
        },
        task_default_queue='default',
        task_default_exchange='default',
        task_default_exchange_type='direct',
        task_default_routing_key='default',
        worker_hijack_root_logger=False,
        worker_log_format="[%(asctime)s: %(levelname)s/%(processName)s] %(message)s",
        worker_task_log_format="[%(asctime)s: %(levelname)s/%(processName)s][%(task_name)s(%(task_id)s)] %(message)s",
    )