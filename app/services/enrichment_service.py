from app.fhir.patient_service import PatientService
from app.fhir.condition_service import ConditionService
from app.fhir.appointment_service import AppointmentService


class EnrichmentService:

    def __init__(self):

        self.patient_service = PatientService()
        self.condition_service = ConditionService()
        self.appointment_service = AppointmentService()

    def enrich(self, record):

        if not getattr(record, "patient_id", None):
            return record

        patient = self.patient_service.get_patient(record.patient_id)

        conditions = self.condition_service.get_conditions(
            record.patient_id
        )

        appointments = self.appointment_service.get_appointments(
            record.patient_id
        )

        record.patient = patient
        record.conditions = conditions
        record.appointments = appointments

        return record