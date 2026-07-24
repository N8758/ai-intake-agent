from typing import Any

from app.fhir.fhir_client import FHIRClient
from app.utils.logger import Logger
from app.utils.exceptions import FHIRException


logger = Logger.get_logger(__name__)


class ConditionService:

    def __init__(self):

        self.client = FHIRClient()

    def get_conditions(self, patient_id: str) -> list[dict[str, Any]]:
        """
        Fetch all conditions for a patient.
        """

        try:

            conditions = self.client.get_conditions(patient_id)

            logger.info(
                "Fetched %d conditions for patient %s.",
                len(conditions),
                patient_id,
            )

            return conditions

        except Exception as exc:

            logger.exception(
                "Failed to fetch conditions for patient %s.",
                patient_id,
            )

            raise FHIRException(str(exc)) from exc

    def get_active_conditions(
        self,
        patient_id: str,
    ) -> list[dict[str, Any]]:
        """
        Return only active conditions.
        """

        conditions = self.get_conditions(patient_id)

        active_conditions = []

        for condition in conditions:

            clinical_status = (
                condition.get("clinicalStatus", {})
                .get("coding", [{}])[0]
                .get("code", "")
                .lower()
            )

            if clinical_status == "active":
                active_conditions.append(condition)

        return active_conditions

    def has_active_conditions(
        self,
        patient_id: str,
    ) -> bool:
        """
        Check whether the patient has any active conditions.
        """

        return len(
            self.get_active_conditions(patient_id)
        ) > 0

    def search(self, **filters):
        """
        Search Condition resources using FHIR parameters.
        """

        try:

            return self.client.search_resource(
                resource_type="Condition",
                **filters,
            )

        except Exception as exc:

            logger.exception(
                "Condition search failed."
            )

            raise FHIRException(str(exc)) from exc