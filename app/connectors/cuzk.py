from __future__ import annotations

# TODO: Implement ČÚZK WFS connector
# endpoint: https://services.cuzk.cz/wfs/...
# Documentation: https://www.cuzk.cz/Uvod/Produkty-a-sluzby/INSPIRE/Stahovaci-sluzby.aspx

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class ConnectorError(Exception):
    """Raised when a connector is not configured or the external service is unavailable."""


class CUZKConnector:
    """
    Connector for the Czech ČÚZK (Český úřad zeměměřický a katastrální) WFS service.

    ČÚZK provides WFS access to cadastral data (parcels, buildings, ownership).
    Configure CUZK_WFS_URL in .env to enable this connector.
    """

    def __init__(self) -> None:
        self.wfs_url = settings.CUZK_WFS_URL
        self.wfs_version = settings.CUZK_WFS_VERSION

    def _check_configured(self) -> None:
        if not self.wfs_url:
            raise ConnectorError(
                "ČÚZK WFS connector not yet configured. Set CUZK_WFS_URL in .env. "
                "See: https://www.cuzk.cz/Uvod/Produkty-a-sluzby/INSPIRE/Stahovaci-sluzby.aspx"
            )

    def get_parcel_by_id(self, parcel_id: str) -> dict:
        """
        Fetch parcel details from ČÚZK WFS by parcel identifier.

        Raises:
            ConnectorError: When ČÚZK WFS is not configured.
        """
        self._check_configured()
        # TODO: Implement actual WFS GetFeature request
        raise ConnectorError("ČÚZK WFS connector not yet configured. Set CUZK_WFS_URL in .env")

    def get_parcels_in_area(self, bbox: tuple[float, float, float, float], srid: int = 5514) -> list[dict]:
        """
        Fetch parcels within a bounding box from ČÚZK WFS.

        Raises:
            ConnectorError: When ČÚZK WFS is not configured.
        """
        self._check_configured()
        # TODO: Implement actual WFS GetFeature request with BBOX filter
        raise ConnectorError("ČÚZK WFS connector not yet configured. Set CUZK_WFS_URL in .env")
