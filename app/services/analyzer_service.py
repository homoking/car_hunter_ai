import logging
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.models.vehicle import Vehicle
from app.models.market_average import MarketAverage
from app.models.alert import Alert, AlertType
from app.core.config import settings

logger = logging.getLogger(__name__)


def calculate_market_averages(db: Session) -> int:
    """Recalculate and persist average price per (brand, model, year) group."""
    rows = db.execute(
        select(
            Vehicle.brand,
            Vehicle.model,
            Vehicle.year,
            func.avg(Vehicle.price).label("avg_price"),
            func.count(Vehicle.id).label("cnt"),
        )
        .where(Vehicle.price.isnot(None))
        .group_by(Vehicle.brand, Vehicle.model, Vehicle.year)
    ).all()

    for row in rows:
        avg = db.scalar(
            select(MarketAverage).where(
                MarketAverage.brand == row.brand,
                MarketAverage.model == row.model,
                MarketAverage.year == row.year,
            )
        )
        if avg is None:
            avg = MarketAverage(brand=row.brand, model=row.model, year=row.year)
            db.add(avg)
        avg.average_price = int(row.avg_price)
        avg.listing_count = row.cnt
        avg.updated_at = datetime.utcnow()

    db.commit()
    logger.info("Updated %d market average records", len(rows))
    return len(rows)


def detect_opportunities(db: Session) -> int:
    """Flag undervalued vehicles (price ≤ avg × threshold)."""
    averages = db.scalars(select(MarketAverage)).all()
    found = 0
    for avg in averages:
        threshold_price = int(avg.average_price * settings.undervalued_threshold)
        candidates = db.scalars(
            select(Vehicle).where(
                Vehicle.brand == avg.brand,
                Vehicle.model == avg.model,
                Vehicle.year == avg.year,
                Vehicle.price <= threshold_price,
                Vehicle.price.isnot(None),
            )
        ).all()
        for vehicle in candidates:
            already_alerted = db.scalar(
                select(Alert).where(
                    Alert.vehicle_id == vehicle.id,
                    Alert.alert_type == AlertType.UNDERVALUED,
                    Alert.sent.is_(False),
                )
            )
            if not already_alerted:
                db.add(Alert(vehicle_id=vehicle.id, alert_type=AlertType.UNDERVALUED))
                found += 1
    db.commit()
    logger.info("Detected %d new undervalued opportunities", found)
    return found
