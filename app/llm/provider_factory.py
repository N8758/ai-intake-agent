from app.settings import settings
from app.llm.gemini_client import GeminiClient
from app.llm.groq_client import GroqClient


class LLMProviderFactory:

    @staticmethod
    def get_provider():

        provider = settings.LLM_PROVIDER.lower()

        if provider == "gemini":
            return GeminiClient()

        if provider == "groq":
            return GroqClient()

        raise ValueError(f"Unsupported LLM Provider: {provider}")

    @staticmethod
    def get_fallback_provider():

        provider = settings.LLM_PROVIDER.lower()

        if provider == "gemini":
            return GroqClient()

        if provider == "groq":
            return GeminiClient()

        raise ValueError(f"Unsupported LLM Provider: {provider}")

    @staticmethod
    def generate(
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.3,
    ) -> str:

        provider = LLMProviderFactory.get_provider()

        try:
            return provider.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=temperature,
            )

        except Exception:
            fallback = LLMProviderFactory.get_fallback_provider()

            return fallback.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=temperature,
            )