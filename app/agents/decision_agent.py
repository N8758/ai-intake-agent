class DecisionAgent:

    def run(self, record, classification_result):

        decision = classification_result.get("decision", "REVIEW")

        record.ai_decision = decision

        return record