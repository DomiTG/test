from __future__ import annotations

# TODO: Implement RÚIAN SOAP/REST API connector
# endpoint: https://vdp.cuzk.cz/vdp/ruian/vymennyformat/...
# Documentation: https://www.cuzk.cz/Uvod/Produkty-a-sluzby/RUIAN/RUIAN.aspx

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class ConnectorError(Exception):
    """Raised when a connector is not configured or the external service is unavailable."""


class RUIANConnector:
    """
    Connector for the Czech RÚIAN (Registr územní identifikace, adres a nemovitostí) service.

    RÚIAN is the authoritative register of addresses, buildings, and land parcels in the Czech Republic.
    Configure RUIAN_SERVICE_URL and optionally RUIAN_API_KEY in .env to enable this connector.
    """

    def __init__(self) -> None:
        self.service_url = settings.RUIAN_SERVICE_URL
        self.api_key = settings.RUIAN_API_KEY

    def _check_configured(self) -> None:
        if not self.service_url:
            raise ConnectorError(
                "RÚIAN connector not yet configured. Set RUIAN_SERVICE_URL in .env. "
                "See: https://www.cuzk.cz/Uvod/Produkty-a-sluzby/RUIAN/RUIAN.aspx"
            )

    def get_address_by_ruian_id(self, ruian_id: int) -> dict:
        """
        Fetch address point details from RÚIAN by RUIAN ID.

        Raises:
            ConnectorError: When RÚIAN is not configured.
        """
        self._check_configured()
        # TODO: Implement actual HTTP/SOAP call to RÚIAN service
        raise ConnectorError("RÚIAN connector not yet configured. Set RUIAN_SERVICE_URL in .env")

    def search_addresses(self, query: str) -> list[dict]:
        """
        Search for addresses in RÚIAN by free-text query.

        Raises:
            ConnectorError: When RÚIAN is not configured.
        """
        self._check_configured()
        # TODO: Implement actual HTTP/SOAP call to RÚIAN service
        raise ConnectorError("RÚIAN connector not yet configured. Set RUIAN_SERVICE_URL in .env")
