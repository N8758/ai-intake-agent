import json
import logging
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from app.llm.prompts import CLASSIFICATION_PROMPT
from app.llm.prompts import SYSTEM_PROMPT
from app.llm.provider_factory import LLMProviderFactory

logger = logging.getLogger(__name__)


class ClassificationResponse(BaseModel):
    classification: str
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    priority: str = "MEDIUM"
    decision: str = "REVIEW"
    reasoning: str = ""

    model_config = ConfigDict(extra="ignore")


class ClassifierAgent:

    def run(self, record):

        prompt = CLASSIFICATION_PROMPT.format(
            record=record.model_dump_json(indent=2)
        )

        response = LLMProviderFactory.generate(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPT,
        )

        try:
            parsed = json.loads(response)
            validated = ClassificationResponse.model_validate(parsed)
            return validated.model_dump()
        except (json.JSONDecodeError, ValidationError) as exc:
            logger.warning("Invalid classifier LLM response: %s", type(exc).__name__)

            return {
                "classification": "UNKNOWN",
                "priority": "MEDIUM",
                "decision": "REVIEW",
                "confidence": 0.0,
                "reasoning": response,
            }