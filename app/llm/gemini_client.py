from google import genai
from google.genai import types

from app.settings import settings


class GeminiClient:

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY,
            http_options=types.HttpOptions(
                timeout=int(settings.LLM_TIMEOUT_SECONDS * 1000)
            ),
        )
        self.model = settings.GEMINI_MODEL

    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.3,
    ) -> str:

        contents = prompt

        if system_prompt:
            contents = f"{system_prompt}\n\n{prompt}"

        response = self.client.models.generate_content(
            model=self.model,
            contents=contents,
            config={
                "temperature": temperature,
                "max_output_tokens": 3000,
                "response_mime_type": "application/json",
            },
        )

        return response.text.strip()