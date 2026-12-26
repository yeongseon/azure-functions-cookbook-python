"""Regression tests for #625: failure behavior the reliability recipes document."""

from __future__ import annotations

import json
from typing import Any
from unittest.mock import patch

from azure.core.exceptions import ServiceRequestError
import azure.functions as func
import pytest

from tests._isolation import load_example_module


def _post_order(module: Any, body: str) -> func.HttpResponse:
    handler = next(
        f.get_user_function()
        for f in module.app.get_functions()
        if f.get_function_name() == "create_order"
    )
    request = func.HttpRequest(
        method="POST", url="/api/outbox/orders", params={}, body=body.encode()
    )
    response: func.HttpResponse = handler(request)
    return response


@pytest.mark.parametrize("amount", ['"NaN"', '"sNaN"', '"Infinity"', '"-Infinity"', '"1e999"'])
def test_outbox_rejects_non_finite_amounts(amount: str) -> None:
    module = load_example_module("reliability/outbox_pattern")
    body = f'{{"id": "o-1", "customer_id": "c-1", "amount": {amount}}}'

    with patch.object(module, "_store_order_and_outbox") as store:
        response = _post_order(module, body)

    assert response.status_code == 400
    store.assert_not_called()


@pytest.mark.parametrize(
    "failure,status",
    [(ValueError("Incorrect padding"), 500), (ServiceRequestError("connection refused"), 502)],
)
def test_outbox_does_not_blame_the_client_for_storage_failures(
    failure: Exception, status: int
) -> None:
    module = load_example_module("reliability/outbox_pattern")
    body = '{"id": "o-1", "customer_id": "c-1", "amount": 1}'

    with patch.object(module, "_store_order_and_outbox", side_effect=failure):
        response = _post_order(module, body)

    assert response.status_code == status
    assert str(failure) not in response.get_body().decode()


@pytest.mark.parametrize("value,fails", [(True, True), (False, False), ("false", False)])
def test_poison_demo_fails_only_for_json_true(value: object, fails: bool) -> None:
    module = load_example_module("reliability/poison_message_handling")
    handler = next(
        f.get_user_function()
        for f in module.app.get_functions()
        if f.get_function_name() == "queue_processor"
    )
    body = json.dumps({"order_id": "A300", "should_fail": value}).encode()
    message = func.QueueMessage(id="m-1", body=body)

    if fails:
        with pytest.raises(RuntimeError):
            handler(message)
    else:
        handler(message)
