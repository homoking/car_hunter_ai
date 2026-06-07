from pydantic import BaseModel


class Stats(BaseModel):
    total_listings: int
    total_opportunities: int
    total_price_drops: int
    total_alerts: int
