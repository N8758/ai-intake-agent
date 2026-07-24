from pathlib import Path

import pandas as pd

from app.schemas.lead import Lead


class CSVLoader:

    def __init__(self, file_path: str):
        self.file_path = Path(file_path)

    def load(self) -> list[Lead]:

        if not self.file_path.exists():
            raise FileNotFoundError(
                f"CSV file not found: {self.file_path}"
            )

        dataframe = pd.read_csv(self.file_path)

        records = []

        for row in dataframe.to_dict(orient="records"):

            full_name = str(row.get("full_name", "")).strip()

            first_name = ""
            last_name = ""

            if full_name:
                parts = full_name.split(" ", 1)
                first_name = parts[0]

                if len(parts) > 1:
                    last_name = parts[1]

            lead = Lead(
    source="CSV",
    source_id=str(row.get("source_id", row.get("lead_id", ""))),
    first_name=first_name,
    last_name=last_name,
    full_name=full_name,
    gender=str(row.get("gender", "")),
    date_of_birth=str(row.get("date_of_birth", "")),
    email=row.get("email"),
    phone=str(row.get("phone", "")),
    address=str(row.get("address", row.get("location", ""))),
    city=str(row.get("city", "")),
    state=str(row.get("state", "")),
    country=str(row.get("country", "")),
    condition=str(row.get("condition", "")),
    appointment_date=str(row.get("appointment_date", "")),
    appointment_status=str(row.get("appointment_status", "")),
    lead_status="NEW",
    priority="MEDIUM",
    classification=None,
)

            records.append(lead)

        return records