from dotenv import load_dotenv
import os

load_dotenv()


class Config:
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini").lower()

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")

    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///database/app.db")

    FHIR_BASE_URL = os.getenv(
        "FHIR_BASE_URL",
        "https://r4.smarthealthit.org"
    )

    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    APP_NAME = os.getenv("APP_NAME", "AI Agent Pipeline")
    APP_ENV = os.getenv("APP_ENV", "development")

    PDF_MAX_FILE_SIZE_MB = int(os.getenv("PDF_MAX_FILE_SIZE_MB", "20"))
    PDF_MAX_PAGES = int(os.getenv("PDF_MAX_PAGES", "100"))
    PDF_CLASSIFICATION_CONFIDENCE = float(
        os.getenv("PDF_CLASSIFICATION_CONFIDENCE", "0.65")
    )
    PDF_EXTRACTION_CONFIDENCE = float(
        os.getenv("PDF_EXTRACTION_CONFIDENCE", "0.60")
    )
    LLM_TIMEOUT_SECONDS = float(os.getenv("LLM_TIMEOUT_SECONDS", "20"))

    @classmethod
    def validate(cls):
        required = ["DATABASE_URL", "FHIR_BASE_URL"]
        missing = [key for key in required if not getattr(cls, key, None)]

        if missing:
            raise ValueError(
                f"Missing environment variables: {', '.join(missing)}"
            )

        if cls.LLM_PROVIDER not in {"gemini", "groq"}:
            raise ValueError(
                f"Unsupported LLM_PROVIDER: {cls.LLM_PROVIDER}"
            )

        provider_key = (
            "GEMINI_API_KEY"
            if cls.LLM_PROVIDER == "gemini"
            else "GROQ_API_KEY"
        )
        provider_value = getattr(cls, provider_key)
        if not provider_value:
            raise ValueError(
                f"Missing environment variable for selected provider: {provider_key}"
            )