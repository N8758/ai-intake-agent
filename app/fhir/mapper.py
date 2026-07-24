from app.schemas.unified_record import UnifiedRecord


class FHIRMapper:
    """
    Maps FHIR resources to UnifiedRecord.
    """

    @staticmethod
    def patient_to_record(patient: dict) -> UnifiedRecord:

        name = {}

        if patient.get("name"):
            name = patient["name"][0]

        given = name.get("given", [])
        family = name.get("family", "")

        first_name = given[0] if given else None

        full_name = " ".join(
            part
            for part in [
                first_name,
                family,
            ]
            if part
        )

        telecom = patient.get("telecom", [])

        email = None
        phone = None

        for item in telecom:

            if item.get("system") == "email":
                email = item.get("value")

            elif item.get("system") == "phone":
                phone = item.get("value")

        birth_date = patient.get("birthDate")

        gender = patient.get("gender")

        return UnifiedRecord(
            source="FHIR",
            source_id=patient.get("id"),
            patient_id=patient.get("id"),
            first_name=first_name,
            last_name=family,
            full_name=full_name,
            email=email,
            phone=phone,
            gender=gender,
            birth_date=birth_date,
        )

    @staticmethod
    def condition_to_dict(condition: dict) -> dict:

        code = condition.get("code", {})

        coding = code.get("coding", [])

        return {
            "id": condition.get("id"),
            "status": condition.get("clinicalStatus", {}),
            "display": coding[0].get("display")
            if coding
            else None,
            "code": coding[0].get("code")
            if coding
            else None,
        }

    @staticmethod
    def appointment_to_dict(appointment: dict) -> dict:

        return {
            "id": appointment.get("id"),
            "status": appointment.get("status"),
            "start": appointment.get("start"),
            "end": appointment.get("end"),
            "description": appointment.get("description"),
        }

    @staticmethod
    def merge(
        record: UnifiedRecord,
        conditions: list,
        appointments: list,
    ) -> UnifiedRecord:

        record.conditions = [
            FHIRMapper.condition_to_dict(c)
            for c in conditions
        ]

        record.appointments = [
            FHIRMapper.appointment_to_dict(a)
            for a in appointments
        ]

        return record