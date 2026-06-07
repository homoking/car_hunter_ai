from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models.vehicle import Vehicle
from app.models.alert import Alert, AlertType
from app.schemas.stats import Stats


def get_stats(db: Session) -> Stats:
    total_listings = db.scalar(select(func.count()).select_from(Vehicle)) or 0
    total_alerts = db.scalar(select(func.count()).select_from(Alert)) or 0
    total_opportunities = db.scalar(
        select(func.count()).select_from(Alert).where(Alert.alert_type == AlertType.UNDERVALUED)
    ) or 0
    total_price_drops = db.scalar(
        select(func.count()).select_from(Alert).where(Alert.alert_type == AlertType.PRICE_DROP)
    ) or 0
    return Stats(
        total_listings=total_listings,
        total_opportunities=total_opportunities,
        total_price_drops=total_price_drops,
        total_alerts=total_alerts,
    )
