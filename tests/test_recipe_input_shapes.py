"""Regression tests for #610: wrong input shapes and upstream failures."""

from __future__ import annotations

from typing import Any
from unittest.mock import patch

import azure.functions as func
import pytest
import requests

from tests._isolation import load_example_module


@pytest.mark.parametrize(
    "event,payload",
    [
        ("push", {"repository": "x"}),
        ("push", {"commits": 5}),
        ("pull_request", {"pull_request": []}),
        ("issues", {"issue": "x"}),
    ],
)
def test_webhook_rejects_wrong_field_shapes(event: str, payload: dict[str, Any]) -> None:
    load_example_module("apis-and-ingress/webhook_github")
    from app.services.webhook_service import dispatch_event

    body, status = dispatch_event(event, payload)

    assert status == 400
    assert "error" in body


@pytest.mark.parametrize("payload", [{"name": 123, "email": True}, {"name": [1], "email": {}}])
def test_users_reject_non_string_fields(payload: dict[str, Any]) -> None:
    load_example_module("apis-and-ingress/http_routing_query_body")
    from app.services.user_service import create_user, update_user

    assert create_user(payload)[1] == 400
    assert update_user("1", payload)[1] == 400


@pytest.mark.parametrize(
    "failure,status",
    [
        (requests.Timeout(), 504),
        (requests.ConnectionError(), 502),
        (requests.HTTPError(), 502),
        (ValueError("not json"), 502),
    ],
)
def test_bff_maps_upstream_failures_to_gateway_errors(failure: Exception, status: int) -> None:
    module = load_example_module("apis-and-ingress/bff_facade_api")
    handler = next(
        f.get_user_function()
        for f in module.app.get_functions()
        if f.get_function_name() == "dashboard"
    )
    request = func.HttpRequest(
        method="GET", url="/api/dashboard", params={"customer_id": "c1"}, body=b""
    )

    with patch.object(module, "_fetch_backend", side_effect=failure):
        response = handler(request)

    assert response.status_code == status
    assert b"error" in response.get_body()
