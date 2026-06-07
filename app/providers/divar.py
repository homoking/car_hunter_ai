from app.providers.base import BaseProvider
from app.schemas.vehicle import VehicleCreate


class DivarProvider(BaseProvider):
    """Phase 2 provider — not yet implemented."""

    async def fetch_listings(self) -> list[VehicleCreate]:
        raise NotImplementedError("Divar provider is planned for Phase 2")
