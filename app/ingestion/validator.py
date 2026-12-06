from app.schemas.lead import Lead
from app.schemas.patient import Patient


class Validator:

    @staticmethod
    def validate_lead(lead: Lead) -> bool:
        return (
            bool(lead.first_name)
            and bool(lead.last_name)
        )

    @staticmethod
    def validate_patient(patient: Patient) -> bool:
        return (
            bool(patient.first_name)
            and bool(patient.last_name)
        )

    @staticmethod
    def validate(records):
        valid = []
        invalid = []

        for record in records:
            if isinstance(record, Lead):
                if Validator.validate_lead(record):
                    valid.append(record)
                else:
                    record.validation_passed = False
                    record.validation_errors = ["Missing first name or last name"]
                    invalid.append(record)

            elif isinstance(record, Patient):
                if Validator.validate_patient(record):
                    valid.append(record)
                else:
                    record.validation_passed = False
                    record.validation_errors = ["Missing first name or last name"]
                    invalid.append(record)

        return valid + invalid