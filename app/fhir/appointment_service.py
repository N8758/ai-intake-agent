from datetime import datetime
from typing import Any

from app.fhir.fhir_client import FHIRClient
from app.utils.logger import Logger
from app.utils.exceptions import FHIRException


logger = Logger.get_logger(__name__)


class AppointmentService:

    def __init__(self):

        self.client = FHIRClient()

    def get_appointments(
        self,
        patient_id: str,
    ) -> list[dict[str, Any]]:
        """
        Fetch all appointments for a patient.
        """

        try:

            appointments = self.client.get_appointments(
                patient_id
            )

            logger.info(
                "Fetched %d appointments for patient %s.",
                len(appointments),
                patient_id,
            )

            return appointments

        except Exception as exc:

            logger.exception(
                "Failed to fetch appointments for patient %s.",
                patient_id,
            )

            raise FHIRException(str(exc)) from exc

    def get_upcoming_appointments(
        self,
        patient_id: str,
    ) -> list[dict[str, Any]]:
        """
        Return appointments whose start time is in the future.
        """

        appointments = self.get_appointments(patient_id)

        upcoming = []

        now = datetime.utcnow()

        for appointment in appointments:

            start = appointment.get("start")

            if not start:
                continue

            try:

                appointment_time = datetime.fromisoformat(
                    start.replace("Z", "+00:00")
                )

                if appointment_time.replace(
                    tzinfo=None
                ) >= now:
                    upcoming.append(appointment)

            except Exception:
                continue

        return upcoming

    def get_completed_appointments(
        self,
        patient_id: str,
    ) -> list[dict[str, Any]]:
        """
        Return appointments marked as fulfilled.
        """

        appointments = self.get_appointments(patient_id)

        completed = []

        for appointment in appointments:

            status = appointment.get(
                "status",
                "",
            ).lower()

            if status == "fulfilled":
                completed.append(appointment)

        return completed

    def get_cancelled_appointments(
        self,
        patient_id: str,
    ) -> list[dict[str, Any]]:
        """
        Return cancelled appointments.
        """

        appointments = self.get_appointments(patient_id)

        cancelled = []

        for appointment in appointments:

            status = appointment.get(
                "status",
                "",
            ).lower()

            if status == "cancelled":
                cancelled.append(appointment)

        return cancelled

    def search(self, **filters):
        """
        Search Appointment resources using FHIR parameters.
        """

        try:

            return self.client.search_resource(
                resource_type="Appointment",
                **filters,
            )

        except Exception as exc:

            logger.exception(
                "Appointment search failed."
            )

            raise FHIRException(str(exc)) from exc