import asyncio
import logging
from sqlalchemy import select
from app.tasks.celery_app import celery_app
from app.db.session import SessionLocal
from app.models.alert import Alert, AlertType
from app.models.vehicle import Vehicle
from app.models.subscriber import TelegramSubscriber
from app.models.market_average import MarketAverage
from app.models.price_history import PriceHistory
from app.bot.notifications import build_undervalued_message, build_price_drop_message
from app.core.config import settings

logger = logging.getLogger(__name__)


@celery_app.task(name="app.tasks.notify.send_telegram_alerts_task")
def send_telegram_alerts_task():
    asyncio.run(_send_alerts())


async def _send_alerts():
    from telegram import Bot
    bot = Bot(token=settings.telegram_bot_token)
    db = SessionLocal()
    try:
        subscribers = db.scalars(select(TelegramSubscriber)).all()
        if not subscribers:
            return

        pending = db.scalars(
            select(Alert).where(Alert.sent.is_(False)).limit(50)
        ).all()

        for alert in pending:
            vehicle = db.get(Vehicle, alert.vehicle_id)
            if not vehicle:
                alert.sent = True
                continue

            text = _format_alert(db, alert, vehicle)
            if not text:
                alert.sent = True
                continue

            for sub in subscribers:
                try:
                    await bot.send_message(
                        chat_id=sub.telegram_id,
                        text=text,
                        parse_mode="HTML",
                        disable_web_page_preview=True,
                    )
                except Exception as exc:
                    logger.warning("Failed to send to %d: %s", sub.telegram_id, exc)

            alert.sent = True

        db.commit()
    finally:
        db.close()


def _format_alert(db, alert: Alert, vehicle: Vehicle) -> str | None:
    if alert.alert_type == AlertType.UNDERVALUED:
        avg = db.scalar(
            select(MarketAverage).where(
                MarketAverage.brand == vehicle.brand,
                MarketAverage.model == vehicle.model,
                MarketAverage.year == vehicle.year,
            )
        )
        if not avg:
            return None
        return build_undervalued_message(vehicle, avg)

    if alert.alert_type == AlertType.PRICE_DROP:
        history = db.scalars(
            select(PriceHistory)
            .where(PriceHistory.vehicle_id == vehicle.id)
            .order_by(PriceHistory.changed_at.desc())
        ).first()
        if not history:
            return None
        return build_price_drop_message(vehicle, history)

    return None
