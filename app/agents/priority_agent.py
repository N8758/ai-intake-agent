class PriorityAgent:

    def run(self, record, classification_result):

        priority = classification_result.get("priority", "MEDIUM")

        record.priority = priority

        return record