from app.config import Config


class Settings:
    LLM_PROVIDER = Config.LLM_PROVIDER

    GEMINI_API_KEY = Config.GEMINI_API_KEY
    GEMINI_MODEL = Config.GEMINI_MODEL

    GROQ_API_KEY = Config.GROQ_API_KEY
    GROQ_MODEL = Config.GROQ_MODEL

    DATABASE_URL = Config.DATABASE_URL

    FHIR_BASE_URL = Config.FHIR_BASE_URL

    LOG_LEVEL = Config.LOG_LEVEL
    APP_NAME = Config.APP_NAME
    APP_ENV = Config.APP_ENV


settings = Settings()