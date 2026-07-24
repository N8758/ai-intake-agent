from app.constants import (
    PRIORITY_HIGH,
    PRIORITY_MEDIUM,
    PRIORITY_LOW,
)

VALID_PRIORITIES = {
    PRIORITY_HIGH,
    PRIORITY_MEDIUM,
    PRIORITY_LOW,
}


class ValidationAgent:

    def run(self, record):

        errors = []

        if not record.classification:
            errors.append("Missing classification")

        if record.priority not in VALID_PRIORITIES:
            errors.append("Invalid priority")

        if not record.ai_decision:
            errors.append("Missing AI decision")

        if not record.generated_message:
            errors.append("Generated message is empty")

        if not record.ai_reasoning:
            errors.append("Reasoning is empty")

        record.validation_passed = len(errors) == 0
        record.validation_errors = errors

        return record