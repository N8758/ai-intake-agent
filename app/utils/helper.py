import uuid
import json
from datetime import datetime


class Helper:

    @staticmethod
    def generate_uuid() -> str:

        return str(uuid.uuid4())

    @staticmethod
    def utc_now() -> datetime:

        return datetime.utcnow()

    @staticmethod
    def is_empty(value) -> bool:

        return value is None or value == "" or value == []

    @staticmethod
    def remove_none(data: dict) -> dict:

        return {
            key: value
            for key, value in data.items()
            if value is not None
        }

    @staticmethod
    def to_json(data: dict) -> str:

        return json.dumps(
            data,
            indent=2,
            default=str,
        )

    @staticmethod
    def from_json(text: str):

        return json.loads(text)

    @staticmethod
    def merge_dicts(first: dict, second: dict) -> dict:

        merged = first.copy()
        merged.update(second)

        return merged

    @staticmethod
    def chunk_list(items, size):

        for index in range(0, len(items), size):
            yield items[index:index + size]