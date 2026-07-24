from app.agents.classifier_agent import ClassifierAgent
from app.agents.priority_agent import PriorityAgent
from app.agents.decision_agent import DecisionAgent
from app.agents.reasoning_agent import ReasoningAgent
from app.agents.validation_agent import ValidationAgent


class ClassificationService:

    def __init__(self):

        self.classifier = ClassifierAgent()
        self.priority = PriorityAgent()
        self.decision = DecisionAgent()
        self.reasoning = ReasoningAgent()
        self.validation = ValidationAgent()

    def process(self, record):

        classification = self.classifier.run(record)

        record.classification = classification.get("classification")
        record.confidence = classification.get("confidence", 0.0)

        record = self.priority.run(
            record,
            classification,
        )

        record = self.decision.run(
            record,
            classification,
        )

        record = self.reasoning.run(record)

        record = self.validation.run(record)

        return record