import httpx
from typing import Any

from app.settings import settings
from app.utils.logger import Logger
from app.utils.exceptions import FHIRException


logger = Logger.get_logger(__name__)


class FHIRClient:

    def __init__(self):

        self.base_url = settings.FHIR_BASE_URL.rstrip("/")

        self.timeout = 30

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict | None = None,
    ) -> dict[str, Any]:

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:

            with httpx.Client(timeout=self.timeout) as client:

                response = client.request(
                    method=method,
                    url=url,
                    params=params,
                    headers={
                        "Accept": "application/fhir+json",
                    },
                )

                response.raise_for_status()

                return response.json()

        except Exception as exc:

            logger.exception(
                "FHIR request failed: %s",
                url,
            )

            raise FHIRException(str(exc)) from exc

    def get_patient(
        self,
        patient_id: str,
    ) -> dict[str, Any]:

        return self._request(
            "GET",
            f"Patient/{patient_id}",
        )

    def get_patients(self):

        bundle = self._request(
            "GET",
            "Patient",
        )

        return [
            entry["resource"]
            for entry in bundle.get("entry", [])
        ]

    def get_conditions(
        self,
        patient_id: str,
    ):

        bundle = self._request(
            "GET",
            "Condition",
            params={
                "patient": patient_id,
            },
        )

        return [
            entry["resource"]
            for entry in bundle.get("entry", [])
        ]

    def get_appointments(
        self,
        patient_id: str,
    ):

        bundle = self._request(
            "GET",
            "Appointment",
            params={
                "patient": patient_id,
            },
        )

        return [
            entry["resource"]
            for entry in bundle.get("entry", [])
        ]

    def search_resource(
        self,
        resource_type: str,
        **filters,
    ):

        bundle = self._request(
            "GET",
            resource_type,
            params=filters,
        )

        return [
            entry["resource"]
            for entry in bundle.get("entry", [])
        ]

    def create_resource(
        self,
        resource_type: str,
        resource: dict,
    ):

        url = f"{self.base_url}/{resource_type}"

        try:

            with httpx.Client(timeout=self.timeout) as client:

                response = client.post(
                    url,
                    json=resource,
                    headers={
                        "Content-Type": "application/fhir+json",
                    },
                )

                response.raise_for_status()

                return response.json()

        except Exception as exc:

            logger.exception(
                "Failed to create %s resource.",
                resource_type,
            )

            raise FHIRException(str(exc)) from exc

    def update_resource(
        self,
        resource_type: str,
        resource_id: str,
        resource: dict,
    ):

        url = f"{self.base_url}/{resource_type}/{resource_id}"

        try:

            with httpx.Client(timeout=self.timeout) as client:

                response = client.put(
                    url,
                    json=resource,
                    headers={
                        "Content-Type": "application/fhir+json",
                    },
                )

                response.raise_for_status()

                return response.json()

        except Exception as exc:

            logger.exception(
                "Failed to update %s/%s.",
                resource_type,
                resource_id,
            )

            raise FHIRException(str(exc)) from exc

    def delete_resource(
        self,
        resource_type: str,
        resource_id: str,
    ):

        url = f"{self.base_url}/{resource_type}/{resource_id}"

        try:

            with httpx.Client(timeout=self.timeout) as client:

                response = client.delete(url)

                response.raise_for_status()

                return {
                    "success": True,
                }

        except Exception as exc:

            logger.exception(
                "Failed to delete %s/%s.",
                resource_type,
                resource_id,
            )

            raise FHIRException(str(exc)) from exc