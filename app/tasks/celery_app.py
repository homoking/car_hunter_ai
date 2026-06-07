from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

celery_app = Celery(
    "car_hunter",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks.scrape", "app.tasks.analyze", "app.tasks.notify"],
)

celery_app.conf.beat_schedule = {
    "scrape-bama": {
        "task": "app.tasks.scrape.scrape_bama_task",
        "schedule": settings.scrape_interval_minutes * 60,
    },
    "calculate-market-averages": {
        "task": "app.tasks.analyze.calculate_market_average_task",
        "schedule": settings.market_average_interval_hours * 3600,
    },
    "detect-opportunities": {
        "task": "app.tasks.analyze.detect_opportunities_task",
        "schedule": settings.market_average_interval_hours * 3600,
    },
    "send-telegram-alerts": {
        "task": "app.tasks.notify.send_telegram_alerts_task",
        "schedule": 60,
    },
}
celery_app.conf.timezone = "UTC"
