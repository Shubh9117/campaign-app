"""Base class for all external module integrations."""
import httpx
import structlog

from app.core.config import settings

logger = structlog.get_logger()


class BaseIntegration:
    base_url: str = ""
    timeout: int = settings.INTEGRATION_TIMEOUT_SECONDS

    def __init__(self):
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if not self._client:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers={"X-API-Key": settings.INTEGRATION_API_KEY},
                timeout=self.timeout,
            )
        return self._client

    async def _get(self, path: str, **params) -> dict:
        try:
            client = await self._get_client()
            r = await client.get(path, params=params)
            r.raise_for_status()
            return r.json()
        except Exception as exc:
            logger.warning("integration_get_failed", path=path, error=str(exc))
            raise

    async def close(self):
        if self._client:
            await self._client.aclose()
