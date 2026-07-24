from app.schemas.lead import Lead
from app.schemas.patient import Patient
from app.schemas.unified_record import UnifiedRecord


class Normalizer:

    @staticmethod
    def normalize(records):

        # If a single object is passed, convert it to a list
        if not isinstance(records, list):
            records = [records]

        normalized = []

        for record in records:

            if isinstance(record, Lead):
                normalized.append(
                    UnifiedRecord(
                        source=record.source,
                        source_id=record.source_id,
                        first_name=record.first_name,
                        last_name=record.last_name,
                        full_name=record.full_name,
                        email=record.email,
                        phone=record.phone,
                        address=record.address,
                        city=record.city,
                        state=record.state,
                        country=record.country,
                        lead_status=record.lead_status,
                        priority=record.priority,
                        classification=record.classification,
                    )
                )

            elif isinstance(record, Patient):
                normalized.append(
                    UnifiedRecord(
                        source=record.source,
                        source_id=record.source_id,
                        first_name=record.first_name,
                        last_name=record.last_name,
                        full_name=record.full_name,
                        gender=record.gender,
                        date_of_birth=record.date_of_birth,
                        email=record.email,
                        phone=record.phone,
                        address=record.address,
                        city=record.city,
                        state=record.state,
                        country=record.country,
                        condition=record.condition,
                        appointment_date=record.appointment_date,
                        appointment_status=record.appointment_status,
                        priority=record.priority,
                        classification=record.classification,
                    )
                )

            else:
                raise TypeError(
                    f"Unsupported record type: {type(record)}"
                )

        return normalized