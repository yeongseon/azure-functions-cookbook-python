"""Spec-level proof for the OpenAPI inference recipes.

These tests are the read-side contract for issue #573. They import each recipe,
run :func:`scan_endpoint_metadata` over its ``FunctionApp`` (the same discovery
path the cookbook uses in production), and assert the generated OpenAPI ``200``
schema proves the documented behavior:

* ``openapi_inference`` — the 200 schema is *inferred* from the return
  annotation (registry flag ``_response_inferred`` is ``True``).
* ``openapi_supersedes`` — a validation ``response_model`` *supersedes* the
  inferred annotation (``_response_inferred`` is ``False`` and the richer model
  wins the 200 schema).
* ``openapi_inference_opt_out`` — two equally annotated handlers contrast the
  default inferred ``200`` schema with ``infer_return_types=False``.
"""

from __future__ import annotations

import inspect
import json
import logging
import typing
from typing import Any

import azure.functions as func
from azure_functions_openapi import (
    clear_openapi_registry,
    get_openapi_json,
    scan_endpoint_metadata,
)
from azure_functions_openapi.decorator import get_openapi_registry
import pytest

from tests._isolation import load_example_module

INFERENCE_EXAMPLE = "apis-and-ingress/openapi_inference"
OPT_OUT_EXAMPLE = "apis-and-ingress/openapi_inference_opt_out"
SUPERSEDES_EXAMPLE = "apis-and-ingress/openapi_supersedes"


def _spec_and_registry(example: str) -> tuple[dict[str, Any], dict[str, Any]]:
    clear_openapi_registry()
    module = load_example_module(example)
    scan_endpoint_metadata(module.app)
    spec: dict[str, Any] = json.loads(get_openapi_json())
    registry: dict[str, Any] = dict(get_openapi_registry())
    return spec, registry


def _get_operation(spec: dict[str, Any], path: str) -> dict[str, Any]:
    paths = spec["paths"]
    assert isinstance(paths, dict)
    path_item = paths[path]
    assert isinstance(path_item, dict)
    operation: dict[str, Any] = path_item["get"]
    assert isinstance(operation, dict)
    return operation


def _success_schema(operation: dict[str, Any]) -> dict[str, Any]:
    schema = operation["responses"]["200"]["content"]["application/json"]["schema"]
    assert isinstance(schema, dict)
    return schema


def _resolve_schema(spec: dict[str, Any], schema: dict[str, Any]) -> dict[str, Any]:
    ref = schema.get("$ref")
    if ref is None:
        return schema
    name = ref.split("/")[-1]
    resolved = spec["components"]["schemas"][name]
    assert isinstance(resolved, dict)
    return resolved


def test_inference_recipe_infers_response_from_return_annotation() -> None:
    spec, registry = _spec_and_registry(INFERENCE_EXAMPLE)
    operation = _get_operation(spec, "/api/openapi/inference/greeting")

    assert operation.get("summary") == "Return-type inference demo"
    assert operation.get("description") == (
        "The 200 response schema is inferred from the return annotation."
    )

    schema = _resolve_schema(spec, _success_schema(operation))
    assert set(schema.get("properties", {})) == {"message", "source"}

    assert registry["inferred_greeting"]["_response_inferred"] is True


def test_opt_out_recipe_suppresses_return_annotation_schema() -> None:
    # Given: two handlers with the same Pydantic return annotation.
    spec, registry = _spec_and_registry(OPT_OUT_EXAMPLE)

    # When: one handler uses the default and one sets infer_return_types=False.
    inferred = _get_operation(spec, "/api/openapi/inference/default")
    opted_out = _get_operation(spec, "/api/openapi/inference/opt-out")

    # Then: only the default handler exposes its annotation as a 200 schema.
    inferred_schema = _resolve_schema(spec, _success_schema(inferred))
    assert set(inferred_schema.get("properties", {})) == {"message", "source"}
    opted_out_schema = _success_schema(opted_out)
    assert opted_out_schema == {"type": "object"}
    assert "$ref" not in opted_out_schema
    assert registry["inferred_greeting"]["_response_inferred"] is True
    assert registry["opted_out_greeting"]["_response_inferred"] is False


def test_supersedes_recipe_prefers_validation_response_model() -> None:
    spec, registry = _spec_and_registry(SUPERSEDES_EXAMPLE)
    operation = _get_operation(spec, "/api/openapi/supersedes/greeting")

    assert operation.get("summary") == "Validation supersedes inference"

    schema = _resolve_schema(spec, _success_schema(operation))
    assert set(schema.get("properties", {})) == {"message", "source", "precedence"}, (
        "200 schema must come from the validation response_model, not the "
        "single-field return annotation"
    )

    assert registry["supersedes_greeting"]["_response_inferred"] is False


def test_supersedes_beats_the_bare_inferred_annotation() -> None:
    """The winning schema must be strictly richer than the return annotation.

    The handler is annotated ``-> InferredGreetingResponse`` (only ``message``);
    if inference had won, ``source`` and ``precedence`` would be absent. Their
    presence is the proof that validation superseded inference.
    """
    spec, _ = _spec_and_registry(SUPERSEDES_EXAMPLE)
    operation = _get_operation(spec, "/api/openapi/supersedes/greeting")
    schema = _resolve_schema(spec, _success_schema(operation))
    properties = schema.get("properties", {})
    assert "source" in properties
    assert "precedence" in properties


@pytest.mark.parametrize(
    ("example", "handler_name", "route"),
    [
        (INFERENCE_EXAMPLE, "inferred_greeting", "/api/openapi/inference/greeting"),
        (SUPERSEDES_EXAMPLE, "supersedes_greeting", "/api/openapi/supersedes/greeting"),
    ],
)
def test_recipe_handler_actually_serves_a_request(
    caplog: pytest.LogCaptureFixture, example: str, handler_name: str, route: str
) -> None:
    """Invoke the handler for real; the registry tests never execute one.

    INFO must be enabled explicitly. ``logger.info`` only builds a ``LogRecord``
    when the level passes, so a handler that corrupts the record -- for example
    by passing a reserved key through ``extra`` -- raises in production and
    stays silent in a default-level test run.
    """
    clear_openapi_registry()
    module = load_example_module(example)
    handler = getattr(module, handler_name)

    request = func.HttpRequest(method="GET", url=route, body=b"", params={"name": "Ada"})

    with caplog.at_level(logging.INFO):
        response = handler(request)

    assert response.status_code == 200
    assert json.loads(response.get_body())["message"] == "Hello, Ada!"


@pytest.mark.parametrize("example", [INFERENCE_EXAMPLE, OPT_OUT_EXAMPLE])
def test_registered_handlers_expose_http_response_to_the_worker(example: str) -> None:
    """The worker rejects an HTTP function whose return annotation is not ``HttpResponse``.

    It reads ``typing.get_type_hints`` and ``inspect.signature`` of the registered function,
    both of which follow ``__wrapped__``/``__annotations__`` back to the model-returning
    handler unless the adapter hides them. The module-import tests above never look at this.
    """
    clear_openapi_registry()
    module = load_example_module(example)

    for function in module.app.get_functions():
        user_function = function.get_user_function()
        assert typing.get_type_hints(user_function)["return"] is func.HttpResponse
        assert inspect.signature(user_function).return_annotation is func.HttpResponse
