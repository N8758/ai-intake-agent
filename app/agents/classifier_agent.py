import json

from app.llm.prompts import CLASSIFICATION_PROMPT
from app.llm.prompts import SYSTEM_PROMPT
from app.llm.provider_factory import LLMProviderFactory


class ClassifierAgent:

    def run(self, record):

        prompt = CLASSIFICATION_PROMPT.format(
            record=record.model_dump_json(indent=2)
        )

        response = LLMProviderFactory.generate(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPT,
        )

        # ===== ADD THESE 3 LINES =====
        print("\n========== LLM RESPONSE ==========")
        print(response)
        print("==================================")
        # ==============================

        try:
            return json.loads(response)
        except Exception as e:
            print("JSON Error:", e)

            return {
                "classification": "UNKNOWN",
                "priority": "MEDIUM",
                "decision": "REVIEW",
                "confidence": 0.0,
                "reasoning": response,
            }