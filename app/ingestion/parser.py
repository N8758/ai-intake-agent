from app.schemas.lead import Lead
from app.schemas.patient import Patient


class Parser:

    @staticmethod
    def parse_csv(records: list[Lead]) -> list[Lead]:
        """
        CSVLoader already converts CSV rows into Lead objects.
        Simply return the records.
        """
        return records

    @staticmethod
    def parse_fhir(records: list[dict]) -> list[Patient]:
        """
        Convert FHIR JSON records into Patient objects.
        """
        parsed = []

        for record in records:
            if isinstance(record, Patient):
                parsed.append(record)
            elif isinstance(record, dict):
                parsed.append(Patient(**record))

        return parsed