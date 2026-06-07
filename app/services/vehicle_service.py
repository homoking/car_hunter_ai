import logging
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from app.models.vehicle import Vehicle
from app.models.price_history import PriceHistory
from app.models.alert import Alert, AlertType
from app.schemas.vehicle import VehicleCreate

logger = logging.getLogger(__name__)


def upsert_vehicle(db: Session, data: VehicleCreate) -> tuple[Vehicle, bool, bool]:
    """
    Insert or update a vehicle listing.

    Returns: (vehicle, is_new, price_changed)
    """
    existing = db.scalar(
        select(Vehicle).where(
            Vehicle.source == data.source,
            Vehicle.source_listing_id == data.source_listing_id,
        )
    )

    if existing is None:
        vehicle = Vehicle(**data.model_dump(), first_seen_at=datetime.utcnow())
        db.add(vehicle)
        db.flush()
        db.add(Alert(vehicle_id=vehicle.id, alert_type=AlertType.NEW_LISTING))
        return vehicle, True, False

    price_changed = existing.price != data.price and data.price is not None
    if price_changed:
        db.add(PriceHistory(
            vehicle_id=existing.id,
            old_price=existing.price,
            new_price=data.price,
        ))
        db.add(Alert(vehicle_id=existing.id, alert_type=AlertType.PRICE_DROP))
        existing.price = data.price

    existing.last_seen_at = datetime.utcnow()
    return existing, False, price_changed


def get_vehicles(db: Session, page: int = 1, size: int = 20):
    offset = (page - 1) * size
    total = db.scalar(select(func.count()).select_from(Vehicle))
    items = db.scalars(select(Vehicle).offset(offset).limit(size)).all()
    return total or 0, items


def get_vehicle_by_id(db: Session, vehicle_id: int) -> Vehicle | None:
    return db.get(Vehicle, vehicle_id)
