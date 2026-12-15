"""Regression coverage for #620: Durable recipe behavior the Functions host exposes.

Each case encodes a runtime fact of ``azure-functions-durable`` that the recipes had assumed
away: a missing instance is a status object with no ``runtime_status`` (never ``None``), a
signal without a value has no entity input, and an activity failure reaches the orchestrator
wrapped in host text plus a remote stack trace. The Durable client's network methods are
mocked; the status objects and the entity batch handling are the real SDK ones.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any, cast
from unittest.mock import AsyncMock, MagicMock, patch

import azure.durable_functions as df
from azure.durable_functions.models.DurableOrchestrationStatus import DurableOrchestrationStatus
import azure.functions as func
import pytest

from tests._isolation import load_example_module

_CLIENT_BINDING = json.dumps({"taskHubName": "offline", "creationUrls": {}, "managementUrls": {}})
_MISSING = DurableOrchestrationStatus()


def _handlers(example: str) -> dict[str, Any]:
    module = load_example_module(example)
    return {f.get_function_name(): f.get_user_function() for f in module.app.get_functions()}


def _status(runtime_status: df.OrchestrationRuntimeStatus) -> DurableOrchestrationStatus:
    return DurableOrchestrationStatus(instanceId="x", runtimeStatus=runtime_status)


def test_sdk_reports_a_missing_instance_as_a_status_without_runtime_status() -> None:
    assert _MISSING.runtime_status is None


@pytest.mark.parametrize(
    ("existing", "expect_start"),
    [
        (_MISSING, True),
        (_status(df.OrchestrationRuntimeStatus.Completed), True),
        (_status(df.OrchestrationRuntimeStatus.Canceled), True),
        (_status(df.OrchestrationRuntimeStatus.Running), False),
    ],
)
def test_singleton_monitor_starts_only_when_no_live_instance_exists(
    existing: DurableOrchestrationStatus, expect_start: bool
) -> None:
    module = load_example_module("orchestration-and-workflows/durable_singleton_monitor")
    client = MagicMock()
    client.get_status = AsyncMock(return_value=existing)
    client.start_new = AsyncMock()

    asyncio.run(module._ensure_monitor(client))

    assert client.start_new.await_count == (1 if expect_start else 0)


def _entity_call(
    handle: Any, operations: list[tuple[str, Any]], state: Any = None
) -> dict[str, Any]:
    # The extension sends each operation input as a JSON string holding the SDK-encoded value.
    context = {
        "self": {"name": "counter_entity", "key": "counter"},
        "exists": state is not None,
        "state": state,
        "batch": [
            {"name": name, "input": None if value is None else json.dumps(json.dumps(value))}
            for name, value in operations
        ],
    }
    return cast("dict[str, Any]", json.loads(handle(json.dumps(context))))


def test_counter_entity_handles_signals_sent_without_a_value() -> None:
    handle = _handlers("orchestration-and-workflows/durable_entity_counter")["counter_entity"]

    first = _entity_call(handle, [("add", 3), ("add", 2), ("add", None), ("get", None)])
    assert [r["isError"] for r in first["results"]] == [False] * 4
    assert [json.loads(r["result"]) for r in first["results"]] == [3, 5, 6, 6]

    reset = _entity_call(handle, [("reset", None), ("get", None)], state=first["entityState"])
    assert [json.loads(r["result"]) for r in reset["results"]] == [0, 0]
    assert json.loads(reset["entityState"]) == 0


@pytest.mark.parametrize(
    "request_kwargs",
    [
        {"params": {"value": "abc"}, "body": b""},
        {"params": {}, "body": b"{bad"},
        {"params": {}, "body": b'{"value": "abc"}'},
    ],
)
def test_counter_route_rejects_a_non_integer_value_with_400(request_kwargs: dict[str, Any]) -> None:
    signal = _handlers("orchestration-and-workflows/durable_entity_counter")["signal_counter"]
    request = func.HttpRequest(
        "POST",
        "http://localhost/api/counter/add",
        headers={},
        route_params={"operation": "add"},
        **request_kwargs,
    )

    with patch.object(
        df.DurableOrchestrationClient, "signal_entity", new=AsyncMock()
    ) as signal_mock:
        response = asyncio.run(signal(req=request, client=_CLIENT_BINDING))

    assert response.status_code == 400
    signal_mock.assert_not_awaited()


@pytest.mark.parametrize(
    ("existing", "expected_status", "raised"),
    [
        (_MISSING, 404, False),
        (_status(df.OrchestrationRuntimeStatus.Completed), 409, False),
        (_status(df.OrchestrationRuntimeStatus.Canceled), 409, False),
        (_status(df.OrchestrationRuntimeStatus.Running), 200, True),
    ],
)
def test_approve_reports_unknown_and_finished_instances_as_client_errors(
    existing: DurableOrchestrationStatus, expected_status: int, raised: bool
) -> None:
    approve = _handlers("orchestration-and-workflows/durable_human_interaction")["approve_instance"]
    request = func.HttpRequest(
        "POST",
        "http://localhost/api/approve/job-1",
        headers={},
        route_params={"instance_id": "job-1"},
        body=b"",
    )

    with (
        patch.object(
            df.DurableOrchestrationClient, "get_status", new=AsyncMock(return_value=existing)
        ),
        patch.object(df.DurableOrchestrationClient, "raise_event", new=AsyncMock()) as raise_event,
    ):
        response = asyncio.run(approve(req=request, client=_CLIENT_BINDING))

    assert response.status_code == expected_status
    assert (raise_event.await_count == 1) is raised


def test_saga_error_is_the_activity_message_without_host_wrapper_or_stack_trace() -> None:
    module = load_example_module("orchestration-and-workflows/saga_compensation")
    wrapped = Exception(
        "Activity function 'send_confirmation' failed: RuntimeError: Confirmation dispatch "
        'failed for order ORD-2002 \n {"$type":"System.Exception","RemoteStackTrace":"Traceback"}'
    )

    assert module._plain_error(wrapped) == "Confirmation dispatch failed for order ORD-2002"
    assert module._plain_error(Exception("plain: failure")) == "plain: failure"
