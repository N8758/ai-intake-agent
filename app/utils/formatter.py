from datetime import datetime
from typing import Any


class Formatter:

    @staticmethod
    def format_datetime(value: datetime | None) -> str:

        if value is None:
            return ""

        return value.strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def title_case(text: str | None) -> str:

        if not text:
            return ""

        return text.strip().title()

    @staticmethod
    def normalize_email(email: str | None) -> str:

        if not email:
            return ""

        return email.strip().lower()

    @staticmethod
    def normalize_phone(phone: str | None) -> str:

        if not phone:
            return ""

        return "".join(ch for ch in phone if ch.isdigit())

    @staticmethod
    def confidence_percentage(score: float | None) -> str:

        if score is None:
            return "0%"

        return f"{round(score * 100, 2)}%"

    @staticmethod
    def safe_string(value: Any) -> str:

        if value is None:
            return ""

        return str(value)

    @staticmethod
    def priority_badge(priority: str | None) -> str:

        if not priority:
            return "UNKNOWN"

        return priority.upper()