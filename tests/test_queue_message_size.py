"""Regression tests for #600: oversized messages, a missing container and log injection."""

from __future__ import annotations

import json
import logging
from typing import Any
from unittest.mock import Mock, patch

from azure.core.exceptions import (
    ResourceExistsError,
    ResourceNotFoundError,
    ServiceRequestError,
    ServiceResponseError,
)
import azure.functions as func
import pytest

from tests._isolation import load_example_module


def _request(body: dict[str, Any]) -> func.HttpRequest:
    return func.HttpRequest(
        method="POST", url="https://example.invalid/api", body=json.dumps(body).encode()
    )


# The host indents JSON, so many short items take far more space than the request body.
@pytest.mark.parametrize("payload", [{"text": "x" * 50_000}, {"items": [1] * 6_000}])
def test_oversized_messages_are_rejected_before_anything_is_stored(payload: dict[str, Any]) -> None:
    load_example_module("messaging-and-pubsub/queue_producer")
    from app.functions.enqueue import enqueue_task

    message = Mock()
    response = enqueue_task(req=_request({"task_type": "t", "payload": payload}), msg=message)
    assert response.status_code == 413
    message.set.assert_not_called()

    module = load_example_module("async-apis-and-jobs/queue_backed_job")
    submit = next(
        f.get_user_function()
        for f in module.app.get_functions()
        if f.get_function_name() == "submit_job"
    )
    with (
        patch.object(module, "_write_job_status") as write_status,
        patch.object(module, "_send_job_message") as send,
    ):
        response = submit(req=_request({"job_type": "t", "customer_id": "c", "payload": payload}))
    # The SDK sends compact JSON, so only the payload that is large on the wire is rejected.
    if "text" in payload:
        assert response.status_code == 413
        write_status.assert_not_called()
        send.assert_not_called()
    else:
        assert response.status_code == 202


def _queue_backed_job() -> tuple[Any, Any]:
    module = load_example_module("async-apis-and-jobs/queue_backed_job")
    submit = next(
        f.get_user_function()
        for f in module.app.get_functions()
        if f.get_function_name() == "submit_job"
    )
    return module, submit


def test_a_failed_send_records_nothing_and_returns_the_job_id() -> None:
    module, submit = _queue_backed_job()
    with (
        patch.object(module, "_write_job_status") as write_status,
        patch.object(module, "_send_job_message", side_effect=ServiceResponseError("timed out")),
    ):
        response = submit(req=_request({"job_type": "t", "customer_id": "c"}))

    assert response.status_code == 503
    write_status.assert_not_called()
    body = json.loads(response.get_body())
    assert body["status_url"].endswith(body["job_id"])


@pytest.mark.parametrize(
    "error", [ResourceExistsError("worker wrote"), ServiceRequestError("down")]
)
def test_a_queued_job_stays_accepted_when_its_record_is_not_written(error: Exception) -> None:
    module, submit = _queue_backed_job()
    with (
        patch.object(module, "_write_job_status", side_effect=error) as write_status,
        patch.object(module, "_send_job_message"),
    ):
        response = submit(req=_request({"job_type": "t", "customer_id": "c"}))

    assert response.status_code == 202
    # Create-only, so a record the worker already wrote is never replaced by "accepted".
    assert write_status.call_args.kwargs == {"overwrite": False}


def test_non_ascii_text_counts_as_utf8() -> None:
    load_example_module("messaging-and-pubsub/queue_producer")
    from app.services.enqueue_service import fits_in_queue

    assert fits_in_queue({"text": "\u00e9" * 24_000})
    assert not fits_in_queue({"text": "\u00e9" * 25_000})


def test_first_status_write_creates_the_container() -> None:
    module = load_example_module("async-apis-and-jobs/queue_backed_job")
    service = Mock()
    upload = service.get_blob_client.return_value.upload_blob
    upload.side_effect = [ResourceNotFoundError("ContainerNotFound"), None]

    with patch.object(module, "_blob_service_client", return_value=service):
        module._write_job_status("j-1", {"status": "accepted"})

    service.create_container.assert_called_once_with(module.STATUS_CONTAINER)
    assert upload.call_count == 2


def test_task_type_cannot_forge_a_log_line(caplog: pytest.LogCaptureFixture) -> None:
    load_example_module("messaging-and-pubsub/queue_producer")
    from app.functions.enqueue import enqueue_task

    with caplog.at_level(logging.INFO):
        enqueue_task(req=_request({"task_type": "x\nFORGED"}), msg=Mock())

    assert any("Queued task" in r.getMessage() for r in caplog.records)
    assert all("\n" not in r.getMessage() for r in caplog.records if "Queued" in r.getMessage())
