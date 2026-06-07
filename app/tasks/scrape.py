import asyncio
import logging
from app.tasks.celery_app import celery_app
from app.db.session import SessionLocal
from app.providers.bama import BamaProvider
from app.services.vehicle_service import upsert_vehicle

logger = logging.getLogger(__name__)


@celery_app.task(name="app.tasks.scrape.scrape_bama_task", bind=True, max_retries=3)
def scrape_bama_task(self):
    try:
        listings = asyncio.run(BamaProvider().fetch_listings())
    except Exception as exc:
        logger.error("Scrape failed: %s", exc)
        raise self.retry(exc=exc, countdown=60)

    db = SessionLocal()
    try:
        new_count = price_drop_count = 0
        for listing in listings:
            _, is_new, price_changed = upsert_vehicle(db, listing)
            new_count += int(is_new)
            price_drop_count += int(price_changed)
        db.commit()
        logger.info("Scrape complete: %d new, %d price drops", new_count, price_drop_count)
    except Exception as exc:
        db.rollback()
        raise
    finally:
        db.close()
