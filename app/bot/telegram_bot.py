import logging
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from app.core.config import settings
from app.db.session import SessionLocal
from app.models.subscriber import TelegramSubscriber
from app.models.vehicle import Vehicle
from app.models.alert import Alert, AlertType
from app.services.stats_service import get_stats
from app.bot.notifications import build_undervalued_message

logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db: Session = SessionLocal()
    try:
        tid = update.effective_user.id
        exists = db.scalar(select(TelegramSubscriber).where(TelegramSubscriber.telegram_id == tid))
        if not exists:
            db.add(TelegramSubscriber(telegram_id=tid))
            db.commit()
            await update.message.reply_text("✅ Subscribed! You'll receive car hunting alerts.")
        else:
            await update.message.reply_text("You're already subscribed.")
    finally:
        db.close()


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db: Session = SessionLocal()
    try:
        s = get_stats(db)
        await update.message.reply_text(
            f"📊 <b>System Stats</b>\n\n"
            f"Total vehicles: {s.total_listings:,}\n"
            f"Total alerts: {s.total_alerts:,}\n"
            f"Opportunities: {s.total_opportunities:,}",
            parse_mode="HTML",
        )
    finally:
        db.close()


async def latest(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    from app.models.market_average import MarketAverage
    db: Session = SessionLocal()
    try:
        alerts = db.scalars(
            select(Alert)
            .where(Alert.alert_type == AlertType.UNDERVALUED)
            .order_by(Alert.created_at.desc())
            .limit(5)
        ).all()

        if not alerts:
            await update.message.reply_text("No opportunities found yet.")
            return

        for alert in alerts:
            vehicle = db.get(Vehicle, alert.vehicle_id)
            avg = db.scalar(
                select(MarketAverage).where(
                    MarketAverage.brand == vehicle.brand,
                    MarketAverage.model == vehicle.model,
                    MarketAverage.year == vehicle.year,
                )
            )
            if vehicle and avg:
                await update.message.reply_text(
                    build_undervalued_message(vehicle, avg),
                    parse_mode="HTML",
                    disable_web_page_preview=True,
                )
    finally:
        db.close()


def create_bot() -> Application:
    app = Application.builder().token(settings.telegram_bot_token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("latest", latest))
    return app
