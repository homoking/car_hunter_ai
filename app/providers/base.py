from abc import ABC, abstractmethod
from app.schemas.vehicle import VehicleCreate


class BaseProvider(ABC):
    """All scrapers implement this interface."""

    @abstractmethod
    async def fetch_listings(self) -> list[VehicleCreate]:
        """Scrape and return normalised vehicle listings."""
        ...
