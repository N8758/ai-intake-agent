from dotenv import load_dotenv
import os

load_dotenv()


class Config:
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///database/app.db")

    FHIR_BASE_URL = os.getenv(
        "FHIR_BASE_URL",
        "https://r4.smarthealthit.org"
    )

    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    APP_NAME = os.getenv("APP_NAME", "AI Agent Pipeline")
    APP_ENV = os.getenv("APP_ENV", "development")

    @classmethod
    def validate(cls):
        required = {
            "GEMINI_API_KEY": cls.GEMINI_API_KEY,
            "GROQ_API_KEY": cls.GROQ_API_KEY,
            "DATABASE_URL": cls.DATABASE_URL,
            "FHIR_BASE_URL": cls.FHIR_BASE_URL,
        }

        missing = [key for key, value in required.items() if not value]

        if missing:
            raise ValueError(
                f"Missing environment variables: {', '.join(missing)}"
            )