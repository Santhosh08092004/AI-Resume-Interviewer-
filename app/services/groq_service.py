import httpx

from app.core.config import Settings, get_settings
from app.core.errors import (
    ExternalServiceUnavailableError,
    UpstreamError,
)
from app.utils.jsonutils import extract_json_object

GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"


class GroqService:
    """Thin client around the Groq chat-completions API with JSON retry."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def _require_key(self) -> str:
        if not self.settings.groq_api_key:
            raise ExternalServiceUnavailableError(
                "GROQ_API_KEY is not configured. Add it to .env before using Groq features."
            )
        return self.settings.groq_api_key

    def chat(
        self,
        messages: list[dict[str, str]],
        temperature: float | None = None,
        max_tokens: int | None = None,
        model: str | None = None,
        json_mode: bool = False,
    ) -> str:
        key = self._require_key()
        payload: dict = {
            "model": model or self.settings.groq_model,
            "messages": messages,
            "temperature": self.settings.groq_temperature if temperature is None else temperature,
            "max_tokens": self.settings.groq_max_tokens if max_tokens is None else max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        try:
            with httpx.Client(timeout=self.settings.groq_timeout_seconds) as client:
                response = client.post(
                    GROQ_CHAT_URL,
                    headers={
                        "Authorization": f"Bearer {key}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                )
        except httpx.HTTPError as exc:
            raise UpstreamError(f"Groq request failed: {exc}") from exc

        if response.status_code >= 400:
            raise UpstreamError(
                f"Groq API error {response.status_code}: {response.text[:500]}"
            )

        data = response.json()
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise UpstreamError("Groq returned an unexpected response shape") from exc

    def chat_json(
        self,
        messages: list[dict[str, str]],
        temperature: float | None = None,
        max_tokens: int | None = None,
        model: str | None = None,
    ) -> dict:
        """Request JSON output; retries once if the first response is not valid JSON."""
        first = self.chat(
            messages, temperature=temperature, max_tokens=max_tokens, model=model, json_mode=True
        )
        try:
            return extract_json_object(first)
        except ValueError:
            pass
        second = self.chat(
            messages, temperature=temperature, max_tokens=max_tokens, model=model, json_mode=True
        )
        return extract_json_object(second)
