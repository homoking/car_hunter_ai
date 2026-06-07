from datetime import datetime
from pydantic import BaseModel


class VehicleBase(BaseModel):
    source: str
    source_listing_id: str
    brand: str
    model: str
    year: int
    mileage: int | None = None
    fuel_type: str | None = None
    gearbox: str | None = None
    color: str | None = None
    city: str | None = None
    seller_type: str | None = None
    price: int | None = None
    url: str


class VehicleCreate(VehicleBase):
    pass


class VehicleRead(VehicleBase):
    model_config = {"from_attributes": True}

    id: int
    first_seen_at: datetime
    last_seen_at: datetime
    created_at: datetime


class VehiclePage(BaseModel):
    total: int
    page: int
    size: int
    items: list[VehicleRead]
