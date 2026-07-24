import httpx

from app.settings import settings


class FHIRClient:

    def __init__(self):
        self.base_url = settings.FHIR_BASE_URL.rstrip("/")
        self.timeout = 30

    def _request(self, endpoint: str, params: dict | None = None):
        url = f"{self.base_url}/{endpoint}"

        response = httpx.get(
            url,
            params=params,
            timeout=self.timeout,
            headers={
                "Accept": "application/fhir+json"
            },
        )

        response.raise_for_status()

        return response.json()

    def get_patients(self, limit: int = 15):
        data = self._request(
            "Patient",
            {
                "_count": limit
            },
        )

        return data.get("entry", [])

    def get_patient(self, patient_id: str):
        return self._request(f"Patient/{patient_id}")

    def get_conditions(self, patient_id: str):
        data = self._request(
            "Condition",
            {
                "patient": patient_id
            },
        )

        return data.get("entry", [])

    def get_appointments(self, patient_id: str):
        data = self._request(
            "Appointment",
            {
                "patient": patient_id
            },
        )

        return data.get("entry", [])

    def search_resource(
        self,
        resource: str,
        params: dict | None = None,
    ):
        return self._request(resource, params)