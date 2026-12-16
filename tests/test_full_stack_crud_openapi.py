from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import azure.functions as func
from azure_functions_openapi import (
    OpenAPIRegistry,
    clear_openapi_registry,
    get_openapi_json,
    openapi,
    scan_endpoint_metadata,
)
import pytest

from tests._isolation import load_example_module
from tests._openapi_compat import response_codes

EXAMPLE = "apis-and-ingress/full_stack_crud_api"


@pytest.fixture
def full_stack_spec(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> dict[str, Any]:
    # Given: the full-stack recipe uses an isolated SQLite database
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path / 'items.db'}")
    clear_openapi_registry()
    module = load_example_module(EXAMPLE)

    # When: validation and explicit endpoint metadata are converged
    scan_endpoint_metadata(module.app)

    # Then: the complete document can be generated without a Functions host
    document: dict[str, Any] = json.loads(
        get_openapi_json(title="Full Stack CRUD API", version="1.0.0")
    )
    return document


def test_full_stack_crud_paths_are_documented(full_stack_spec: dict[str, Any]) -> None:
    assert set(full_stack_spec["paths"]) >= {"/api/items", "/api/items/{id}"}
    assert set(full_stack_spec["paths"]["/api/items"]) >= {"get", "post"}
    assert set(full_stack_spec["paths"]["/api/items/{id}"]) >= {"get", "put", "delete"}


def test_full_stack_crud_response_contracts_are_documented(
    full_stack_spec: dict[str, Any],
) -> None:
    paths = full_stack_spec["paths"]

    def codes(path: str, method: str) -> set[str]:
        # Validation releases after 0.18.0 add a 400 (malformed JSON) entry to body
        # operations only; it is shape-checked and ignored, so the test holds for both.
        return response_codes(method, paths[path][method])

    assert codes("/api/items", "get") == {"200", "422"}
    assert codes("/api/items", "post") == {"201", "422"}
    assert codes("/api/items/{id}", "get") == {"200", "404"}
    assert codes("/api/items/{id}", "put") == {"200", "404", "422"}
    assert codes("/api/items/{id}", "delete") == {"204", "404"}


def test_full_stack_crud_models_are_documented(full_stack_spec: dict[str, Any]) -> None:
    paths = full_stack_spec["paths"]
    list_schema = paths["/api/items"]["get"]["responses"]["200"]["content"]["application/json"][
        "schema"
    ]
    create_request = paths["/api/items"]["post"]["requestBody"]["content"]["application/json"][
        "schema"
    ]
    create_response = paths["/api/items"]["post"]["responses"]["201"]["content"][
        "application/json"
    ]["schema"]
    get_response = paths["/api/items/{id}"]["get"]["responses"]["200"]["content"][
        "application/json"
    ]["schema"]
    update_request = paths["/api/items/{id}"]["put"]["requestBody"]["content"]["application/json"][
        "schema"
    ]
    update_response = paths["/api/items/{id}"]["put"]["responses"]["200"]["content"][
        "application/json"
    ]["schema"]

    assert set(list_schema["properties"]) >= {"page", "page_size", "total", "items", "next_link"}
    assert set(create_request["properties"]) == {"name", "description", "price"}
    response_properties = {
        "id",
        "name",
        "description",
        "price",
        "created_at",
        "updated_at",
    }
    assert set(create_response["properties"]) >= response_properties
    assert get_response == {"$ref": "#/components/schemas/ItemResponse"}
    assert set(update_request["properties"]) == {"name", "description", "price"}
    assert set(update_response["properties"]) >= response_properties


def _operations(document: dict[str, Any]) -> set[tuple[str, str, str | None]]:
    return {
        (path, method, operation.get("operationId"))
        for path, methods in document["paths"].items()
        for method, operation in methods.items()
    }


def test_docs_endpoint_is_scoped_to_its_app_next_to_another_app(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # Given: the recipe and an unrelated documented app in the same process
    monkeypatch.setenv("DB_URL", f"sqlite:///{tmp_path / 'items.db'}")
    clear_openapi_registry()
    other = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

    @other.route(route="other", methods=["GET"])
    @openapi(summary="Unrelated endpoint")
    def other_endpoint(req: func.HttpRequest) -> func.HttpResponse:
        return func.HttpResponse("other")

    module = load_example_module(EXAMPLE)
    handler = {f.get_function_name(): f for f in module.app.get_functions()}[
        "openapi_json"
    ].get_user_function()
    request = func.HttpRequest("GET", "http://x/api/openapi.json", body=b"")

    # When: the docs handler is called repeatedly
    first = json.loads(handler(request).get_body())
    second = json.loads(handler(request).get_body())

    # Then: only the recipe's operations are present, with stable IDs, and nothing is added to
    # the default registry (so the other app's metadata is untouched)
    reference = OpenAPIRegistry()
    scan_endpoint_metadata(module.app, registry=reference)
    expected = json.loads(
        get_openapi_json(title="Full Stack CRUD API", version="1.0.0", registry=reference)
    )
    assert not any("other" in path for path in first["paths"])
    assert _operations(first) == _operations(expected)
    assert {m for _, m, _ in _operations(first)} == {"get", "post", "put", "delete"}
    assert first == second
    other_view = OpenAPIRegistry()
    scan_endpoint_metadata(other, registry=other_view)
    other_doc = json.loads(get_openapi_json(registry=other_view))
    assert set(other_doc["paths"]) == {"/api/other"}
