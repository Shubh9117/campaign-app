from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "accredflow",
    broker=settings.REDIS_CELERY_BROKER,
    backend=settings.REDIS_CELERY_BACKEND,
    include=[
        "app.workers.email_tasks",
        "app.workers.reminder_tasks",
        "app.workers.report_tasks",
        "app.workers.cleanup_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    worker_concurrency=settings.CELERY_WORKER_CONCURRENCY,
    task_soft_time_limit=300,
    task_time_limit=600,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    beat_schedule={
        "send-reminders-daily": {
            "task": "app.workers.reminder_tasks.send_campaign_reminders",
            "schedule": crontab(hour=9, minute=0),  # 9am UTC daily
        },
        "close-expired-campaigns": {
            "task": "app.workers.reminder_tasks.close_expired_campaigns",
            "schedule": crontab(hour=0, minute=30),  # 12:30am UTC daily
        },
        "cleanup-expired-tokens": {
            "task": "app.workers.cleanup_tasks.cleanup_expired_tokens",
            "schedule": crontab(hour=2, minute=0),  # 2am UTC daily
        },
    },
)
