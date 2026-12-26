"""Helpers that keep OpenAPI tests valid for Validation releases before and after 0.18.1.

Validation releases after 0.18.0 add two things to generated specs: an optional ``400``
(malformed JSON) response on operations that take a request body, and an
``error_format_version`` property in error envelopes. Both are checked here for their exact
shape and placement before they are ignored, so a wrong one still fails the test.
"""

from __future__ import annotations

from typing import Any

BODY_METHODS = {"post", "put", "patch"}
ERROR_FORMAT_VERSION_SCHEMA = {"type": "integer", "const": 1}


def _error_schema(response: dict[str, Any]) -> dict[str, Any]:
    schema: dict[str, Any] = response["content"]["application/json"]["schema"]
    assert schema["type"] == "object"
    assert schema["required"] == ["detail"]
    assert schema["properties"]["detail"]["type"] == "array"
    return schema


def pop_error_format_version(response: dict[str, Any]) -> None:
    """Validate the optional ``error_format_version`` property, then remove it."""
    properties = _error_schema(response)["properties"]
    if "error_format_version" in properties:
        assert properties.pop("error_format_version") == ERROR_FORMAT_VERSION_SCHEMA


def response_codes(method: str, operation: dict[str, Any]) -> set[str]:
    """Response codes of an operation, ignoring a well-formed malformed-JSON ``400``.

    The ``400`` is only accepted on body operations (POST/PUT/PATCH with a request body).
    """
    responses: dict[str, Any] = operation["responses"]
    codes = set(responses)
    if "400" in codes and method in BODY_METHODS and "requestBody" in operation:
        pop_error_format_version(responses["400"])
        codes.discard("400")
    return codes
