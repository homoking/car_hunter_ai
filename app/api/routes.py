from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.alert import Alert, AlertType
from app.models.vehicle import Vehicle
from app.schemas.vehicle import VehicleRead, VehiclePage
from app.schemas.stats import Stats
from app.services.vehicle_service import get_vehicles, get_vehicle_by_id
from app.services.stats_service import get_stats

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/vehicles", response_model=VehiclePage)
def list_vehicles(page: int = 1, size: int = 20, db: Session = Depends(get_db)):
    size = min(size, 100)
    total, items = get_vehicles(db, page=page, size=size)
    return VehiclePage(total=total, page=page, size=size, items=items)


@router.get("/vehicles/{vehicle_id}", response_model=VehicleRead)
def get_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    vehicle = get_vehicle_by_id(db, vehicle_id)
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return vehicle


@router.get("/opportunities", response_model=list[VehicleRead])
def list_opportunities(limit: int = 20, db: Session = Depends(get_db)):
    limit = min(limit, 100)
    alert_subq = (
        select(Alert.vehicle_id)
        .where(Alert.alert_type == AlertType.UNDERVALUED)
        .distinct()
        .subquery()
    )
    vehicles = db.scalars(
        select(Vehicle)
        .where(Vehicle.id.in_(select(alert_subq)))
        .order_by(Vehicle.last_seen_at.desc())
        .limit(limit)
    ).all()
    return vehicles


@router.get("/stats", response_model=Stats)
def system_stats(db: Session = Depends(get_db)):
    return get_stats(db)
