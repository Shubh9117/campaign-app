from app.core.config import settings
from app.integrations.base_integration import BaseIntegration


class MOUIntegration(BaseIntegration):
    base_url = settings.MOU_MODULE_URL

    async def get_recruiter_contacts(
        self,
        institution_id: str,
        department_id: str | None = None,
    ) -> list[dict]:
        """Fetch recruiter contacts from MOU partner companies."""
        try:
            params = {"institution_id": institution_id}
            if department_id:
                params["department_id"] = department_id
            data = await self._get("/api/v1/mou/recruiters", **params)
            return data.get("data", [])
        except Exception:
            return []
