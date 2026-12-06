from app.settings import settings
import logging
from functools import lru_cache

logger = logging.getLogger(__name__)


class ProviderUnavailableError(RuntimeError):
    def __init__(
        self,
        reason: str,
        category: str = "AI_UNAVAILABLE",
        provider: str | None = None,
        fallback_provider: str | None = None,
    ):
        super().__init__(reason)
        self.reason = reason
        self.category = category
        self.provider = provider
        self.fallback_provider = fallback_provider


class LLMProviderFactory:
    _exhausted_providers = set()
    _lock = __import__("threading").Lock()
    _last_success_provider = None
    _fallback_used = False

    @staticmethod
    def _sanitize_provider_error(provider: str, exc: Exception) -> dict:
        text = str(exc).lower()
        if "invalid api key" in text or "invalid_api_key" in text or "unauthorized" in text or "401" in text:
            return {
                "category": "INVALID_API_KEY",
                "reason": f"{provider} credentials are invalid or unauthorized.",
            }
        if "429" in text or "rate" in text or "quota" in text or "resource_exhausted" in text:
            return {
                "category": "PROVIDER_QUOTA",
                "reason": f"{provider} quota or rate limit was reached.",
            }
        if "timeout" in text or "timed out" in text or "deadline" in text:
            return {
                "category": "AI_TIMEOUT",
                "reason": f"{provider} did not respond before the configured timeout.",
            }
        if "404" in text or "model" in text and ("not found" in text or "does not exist" in text or "not available" in text):
            return {
                "category": "MODEL_UNAVAILABLE",
                "reason": f"{provider} is configured with an unavailable model.",
            }
        if "bad gateway" in text or "503" in text or "502" in text or "temporarily" in text:
            return {
                "category": "PROVIDER_TEMPORARY",
                "reason": f"{provider} is temporarily unavailable.",
            }
        return {
            "category": "PROVIDER_ERROR",
            "reason": f"{provider} could not complete the AI request.",
        }

    @staticmethod
    @lru_cache(maxsize=2)
    def _cached_primary(provider: str):
        if provider == "gemini":
            from app.llm.gemini_client import GeminiClient
            return GeminiClient()
        if provider == "groq":
            from app.llm.groq_client import GroqClient
            return GroqClient()
        raise ValueError(f"Unsupported LLM Provider: {provider}")

    @staticmethod
    @lru_cache(maxsize=2)
    def _cached_fallback(provider: str):
        if provider == "gemini":
            if not settings.GROQ_API_KEY:
                raise RuntimeError("Groq fallback is not configured")
            from app.llm.groq_client import GroqClient
            return GroqClient()
        if provider == "groq":
            if not settings.GEMINI_API_KEY:
                raise RuntimeError("Gemini fallback is not configured")
            from app.llm.gemini_client import GeminiClient
            return GeminiClient()
        raise ValueError(f"Unsupported LLM Provider: {provider}")

    @staticmethod
    def get_provider():
        return LLMProviderFactory._cached_primary(
            settings.LLM_PROVIDER.lower()
        )

    @staticmethod
    def get_fallback_provider():
        return LLMProviderFactory._cached_fallback(
            settings.LLM_PROVIDER.lower()
        )

    @staticmethod
    def generate(
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.3,
    ) -> str:

        LLMProviderFactory._fallback_used = False
        try:
            provider_name = settings.LLM_PROVIDER.lower()
            provider = LLMProviderFactory.get_provider()
            if provider_name in LLMProviderFactory._exhausted_providers:
                raise ProviderUnavailableError(
                    f"{provider_name} provider is temporarily unavailable"
                )
            response = provider.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=temperature,
            )
            LLMProviderFactory._last_success_provider = provider_name
            with LLMProviderFactory._lock:
                LLMProviderFactory._exhausted_providers.discard(provider_name)
            return response
        except Exception as exc:
            primary_name = settings.LLM_PROVIDER.lower()
            primary_error = LLMProviderFactory._sanitize_provider_error(
                primary_name,
                exc,
            )
            with LLMProviderFactory._lock:
                LLMProviderFactory._exhausted_providers.add(primary_name)
            logger.warning(
                "Primary AI provider failed category=%s",
                primary_error["category"],
            )
            try:
                fallback = LLMProviderFactory.get_fallback_provider()
                fallback_name = "groq" if primary_name == "gemini" else "gemini"
                if fallback_name in LLMProviderFactory._exhausted_providers:
                    raise ProviderUnavailableError(
                        "Both configured AI providers are unavailable.",
                        category="AI_UNAVAILABLE",
                        provider=primary_name,
                        fallback_provider=fallback_name,
                    )
                response = fallback.generate(
                    prompt=prompt,
                    system_prompt=system_prompt,
                    temperature=temperature,
                )
                LLMProviderFactory._fallback_used = True
                LLMProviderFactory._last_success_provider = fallback_name
                return response
            except Exception as fallback_exc:
                fallback_name = "groq" if primary_name == "gemini" else "gemini"
                fallback_error = (
                    LLMProviderFactory._sanitize_provider_error(
                        fallback_name,
                        fallback_exc,
                    )
                    if not isinstance(fallback_exc, ProviderUnavailableError)
                    else {
                        "category": fallback_exc.category,
                        "reason": fallback_exc.reason,
                    }
                )
                with LLMProviderFactory._lock:
                    LLMProviderFactory._exhausted_providers.add(fallback_name)
                logger.error("AI providers are temporarily unavailable")
                raise ProviderUnavailableError(
                    (
                        f"{primary_error['reason']} "
                        f"Fallback {fallback_error['reason']}"
                    ),
                    category="AI_UNAVAILABLE",
                    provider=primary_name,
                    fallback_provider=fallback_name,
                ) from fallback_exc

    @staticmethod
    def clear_exhausted(provider_name: str | None = None) -> None:
        with LLMProviderFactory._lock:
            if provider_name:
                LLMProviderFactory._exhausted_providers.discard(
                    provider_name.lower()
                )
            else:
                LLMProviderFactory._exhausted_providers.clear()