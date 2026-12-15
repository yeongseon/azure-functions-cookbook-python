"""Regression coverage for #604: the documented local flow reaches the offline fallback.

``cp local.settings.json.example local.settings.json`` used to copy non-empty placeholder
endpoints and keys. The recipes treat any non-empty value as configured, so the first request
went to the real client and failed instead of taking the documented offline path. The same
recipe family also needs ``embedding-vector-search`` to report provider failures and a half
configured setup instead of a bare 500 or silently canned data.
"""

from __future__ import annotations

import json
from typing import Any

import azure.functions as func
import pytest

from tests._isolation import EXAMPLES_DIR, load_example_module

RECIPES = [
    "ai_image_generation",
    "durable_ai_pipeline",
    "embedding_vector_search",
    "openai_direct_chat",
    "streaming_ai_response",
]
SEARCH_EXAMPLE = "ai-and-agents/embedding_vector_search"
SENTINEL = "sentinel-secret"


@pytest.mark.parametrize("recipe", RECIPES)
def test_example_settings_leave_azure_credentials_empty(recipe: str) -> None:
    values = json.loads(
        (EXAMPLES_DIR / "ai-and-agents" / recipe / "local.settings.json.example").read_text(
            encoding="utf-8"
        )
    )["Values"]
    credentials = {
        name: value for name, value in values.items() if name.endswith(("_ENDPOINT", "_KEY"))
    }

    assert credentials
    assert all(value == "" for value in credentials.values())


class _FakeEmbeddings:
    def __init__(self, error: Exception | None) -> None:
        self._error = error

    def create(self, **_: Any) -> Any:
        if self._error is not None:
            raise self._error
        raise AssertionError("the provider call must not succeed in these tests")


class _FakeOpenAI:
    error: Exception | None = None

    def __init__(self, **_: Any) -> None:
        self.embeddings = _FakeEmbeddings(type(self).error)


class _FakeSearchClient:
    def __init__(self, **_: Any) -> None:
        pass


def _search(
    monkeypatch: pytest.MonkeyPatch, env: dict[str, str], provider_fails: bool = False
) -> func.HttpResponse:
    for name in (
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_KEY",
        "AI_SEARCH_ENDPOINT",
        "AI_SEARCH_KEY",
    ):
        monkeypatch.delenv(name, raising=False)
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    module = load_example_module(SEARCH_EXAMPLE)
    _FakeOpenAI.error = module.OpenAIError(SENTINEL) if provider_fails else None
    monkeypatch.setattr(module, "AzureOpenAI", _FakeOpenAI)
    monkeypatch.setattr(module, "SearchClient", _FakeSearchClient)
    monkeypatch.setattr(module, "AzureKeyCredential", lambda key: key)
    monkeypatch.setattr(module, "VectorizedQuery", lambda **kwargs: kwargs)
    handler = next(
        f for f in module.app.get_functions() if f.get_function_name() == "search"
    ).get_user_function()
    request = func.HttpRequest(
        "POST", "/api/search", body=json.dumps({"query": "functions"}).encode(), headers={}
    )
    response = handler(request, context=None)
    assert isinstance(response, func.HttpResponse)
    return response


def test_search_without_credentials_returns_the_offline_result(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    response = _search(monkeypatch, {})

    assert response.status_code == 200
    assert json.loads(response.get_body())["results"][0]["id"] == "doc-1"


def test_search_with_only_one_service_configured_is_reported(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    response = _search(
        monkeypatch,
        {"AZURE_OPENAI_ENDPOINT": "https://example.invalid", "AZURE_OPENAI_KEY": SENTINEL},
    )

    assert response.status_code == 503
    assert SENTINEL.encode() not in response.get_body()


def test_search_provider_failure_is_a_generic_502(monkeypatch: pytest.MonkeyPatch) -> None:
    env = {
        "AZURE_OPENAI_ENDPOINT": "https://example.invalid",
        "AZURE_OPENAI_KEY": SENTINEL,
        "AI_SEARCH_ENDPOINT": "https://search.invalid",
        "AI_SEARCH_KEY": SENTINEL,
    }
    response = _search(monkeypatch, env, provider_fails=True)

    assert response.status_code == 502
    body = response.get_body()
    assert SENTINEL.encode() not in body and b"invalid" not in body
