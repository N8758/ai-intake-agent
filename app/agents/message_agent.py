from app.llm.prompts import MESSAGE_PROMPT
from app.llm.prompts import SYSTEM_PROMPT
from app.llm.provider_factory import LLMProviderFactory


class MessageAgent:

    def run(self, record):

        prompt = MESSAGE_PROMPT.format(
            record=record.model_dump_json(indent=2),
            decision=record.ai_decision,
        )

        message = LLMProviderFactory.generate(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPT,
        )

        record.generated_message = message.strip()

        return record