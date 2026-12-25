"""Shared backend client for Vaani's single-worker application."""

import httpx
from sarvamai import AsyncSarvamAI
from sarvamai.core import ApiError

from app.core.config import Settings

SUPPORTED_LANGUAGES = frozenset({"te-IN", "hi-IN", "en-IN"})
TIMEOUT_SECONDS = 15.0

_client: AsyncSarvamAI | None = None
_http: httpx.AsyncClient | None = None


def check_language(code: str) -> None:
    if code not in SUPPORTED_LANGUAGES:
        raise ValueError("Unsupported language. Use te-IN, hi-IN or en-IN.")


class ProviderError(Exception):
    def __init__(self, message: str, status_code: int):
        super().__init__(message)
        self.status_code = status_code

    @classmethod
    def from_api_error(cls, error: ApiError) -> "ProviderError":
        # Never include raw provider responses or headers in user-facing errors.
        status = error.status_code or 502
        message = {
            400: "Sarvam rejected the translation request.",
            401: "Sarvam authentication failed.",
            403: "Sarvam denied access to translation.",
            429: "Sarvam rate limit reached. Please try again later.",
        }.get(status, "Sarvam could not complete the translation.")
        return cls(message, status)


def get_client() -> AsyncSarvamAI:
    global _client, _http
    if _client is None:
        settings = Settings()
        key = settings.sarvam_api_key.get_secret_value().strip()
        if not key:
            raise ProviderError("Sarvam API key is missing from backend settings.", 503)
        # The SDK accepts an HTTP client but has no public async close method.
        _http = httpx.AsyncClient(timeout=TIMEOUT_SECONDS)
        _client = AsyncSarvamAI(
            api_subscription_key=key, timeout=TIMEOUT_SECONDS, httpx_client=_http
        )
    return _client


async def close_client() -> None:
    global _client, _http
    http, _client, _http = _http, None, None
    if http is not None:
        await http.aclose()
