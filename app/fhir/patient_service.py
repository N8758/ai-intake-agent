from typing import Any

from app.fhir.fhir_client import FHIRClient
from app.utils.logger import Logger
from app.utils.exceptions import FHIRException


logger = Logger.get_logger(__name__)


class PatientService:

    def __init__(self):

        self.client = FHIRClient()

    def get_patient(self, patient_id: str) -> dict[str, Any]:

        try:

            patient = self.client.get_patient(patient_id)

            logger.info(
                "Patient %s fetched successfully.",
                patient_id,
            )

            return patient

        except Exception as exc:

            logger.exception(
                "Failed to fetch patient %s.",
                patient_id,
            )

            raise FHIRException(str(exc)) from exc

    def get_all_patients(self):

        try:

            patients = self.client.get_patients()

            logger.info(
                "Fetched %d patients.",
                len(patients),
            )

            return patients

        except Exception as exc:

            logger.exception(
                "Failed to fetch patients."
            )

            raise FHIRException(str(exc)) from exc

    def search(self, **filters):

        try:

            patients = self.client.search_resource(
                resource_type="Patient",
                **filters,
            )

            logger.info(
                "Patient search completed."
            )

            return patients

        except Exception as exc:

            logger.exception(
                "Patient search failed."
            )

            raise FHIRException(str(exc)) from exc

    def exists(self, patient_id: str) -> bool:

        try:

            patient = self.client.get_patient(patient_id)

            return patient is not None

        except Exception:

            return False