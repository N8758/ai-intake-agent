from app.agents.classifier_agent import ClassifierAgent
from app.agents.priority_agent import PriorityAgent


class AgentWorkflow:

    def __init__(self):
        self.classifier = ClassifierAgent()
        self.priority = PriorityAgent()

    def run(self, record):

        classification = self.classifier.run(record)

        record.classification = classification.get("classification")
        record.ai_decision = classification.get("decision")
        record.ai_reasoning = classification.get("reasoning")
        record.confidence = classification.get("confidence")

        record = self.priority.run(
            record,
            classification,
        )

        return record