from app.llm.prompts import SUMMARY_PROMPT
from app.llm.prompts import SYSTEM_PROMPT
from app.llm.provider_factory import LLMProviderFactory


class SummaryAgent:

    def run(self, record):

        prompt = SUMMARY_PROMPT.format(
            record=record.model_dump_json(indent=2)
        )

        summary = LLMProviderFactory.generate(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPT,
            temperature=0.2,
        )

        record.summary = summary.strip()

        return record