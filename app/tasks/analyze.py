from app.tasks.celery_app import celery_app
from app.db.session import SessionLocal
from app.services.analyzer_service import calculate_market_averages, detect_opportunities


@celery_app.task(name="app.tasks.analyze.calculate_market_average_task")
def calculate_market_average_task():
    db = SessionLocal()
    try:
        calculate_market_averages(db)
    finally:
        db.close()


@celery_app.task(name="app.tasks.analyze.detect_opportunities_task")
def detect_opportunities_task():
    db = SessionLocal()
    try:
        detect_opportunities(db)
    finally:
        db.close()
