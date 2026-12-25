import asyncio
import json
from secrets import token_hex
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import httpx
import pytest
from sarvamai.core import ApiError

from app.services import sarvam, translator
from app.services.sarvam import ProviderError


@pytest.fixture
def fake(monkeypatch):
    call = AsyncMock(return_value=SimpleNamespace(translated_text="नमस्ते"))
    client = SimpleNamespace(text=SimpleNamespace(translate=call))
    monkeypatch.setattr(translator, "get_client", Mock(return_value=client))
    return call


def test_translation(fake):
    assert asyncio.run(translator.translate("Hello", "en-IN", "hi-IN")) == "नमस्ते"
    fake.assert_awaited_once_with(
        input="Hello", source_language_code="en-IN", target_language_code="hi-IN",
        model="sarvam-translate:v1", mode="formal",
    )


@pytest.mark.parametrize("text,target", [("", "te-IN"), ("  ", "hi-IN"), ("Hello", "en-IN")])
def test_no_request(fake, text, target):
    assert asyncio.run(translator.translate(text, "en-IN", target)) == text
    translator.get_client.assert_not_called()


@pytest.mark.parametrize("source,target", [("fr-FR", "te-IN"), ("en-IN", "auto")])
def test_invalid_language(fake, source, target):
    with pytest.raises(ValueError, match="Unsupported"):
        asyncio.run(translator.translate("Hello", source, target))
    fake.assert_not_awaited()


def test_limit(fake):
    asyncio.run(translator.translate("a" * 2000, "te-IN", "hi-IN"))
    with pytest.raises(ValueError, match="2000"):
        asyncio.run(translator.translate("a" * 2001, "te-IN", "hi-IN"))
    fake.assert_awaited_once()


@pytest.mark.parametrize("error,status", [
    (ApiError(status_code=401, body="private"), 401),
    (ApiError(status_code=429), 429),
    (ApiError(), 502),
    (httpx.ReadTimeout("private"), 504),
    (httpx.ConnectError("private"), 502),
])
def test_provider_failure(fake, error, status):
    fake.side_effect = error
    with pytest.raises(ProviderError) as caught:
        asyncio.run(translator.translate("Hello", "en-IN", "te-IN"))
    assert caught.value.status_code == status
    assert "private" not in str(caught.value)
    fake.assert_awaited_once()


def test_missing_key():
    with pytest.raises(ProviderError, match="missing") as caught:
        sarvam.get_client()
    assert caught.value.status_code == 503


def test_installed_sdk_offline(monkeypatch):
    # Exercise SDK serialization and parsing against an in-memory HTTP transport.
    def respond(request):
        assert request.extensions["timeout"]["read"] == 15
        assert json.loads(request.content)["model"] == "sarvam-translate:v1"
        return httpx.Response(200, json={"translated_text": "Hello", "source_language_code": "te-IN"})

    http = httpx.AsyncClient(transport=httpx.MockTransport(respond))
    monkeypatch.setenv("SARVAM_API_KEY", token_hex())
    monkeypatch.setattr(sarvam.httpx, "AsyncClient", Mock(return_value=http))

    async def run():
        try:
            assert sarvam.get_client() is sarvam.get_client()
            assert await translator.translate("నమస్కారం", "te-IN", "en-IN") == "Hello"
        finally:
            await sarvam.close_client()
        assert http.is_closed

    asyncio.run(run())
