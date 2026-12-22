"""Spec-level proof that the HTTP starters restored for the Python worker keep their 202 contract.

Moving ``@app.durable_client_input`` / ``@app.queue_output`` directly under ``@app.route`` must not
drop the OpenAPI metadata: each starter returns 202, so the spec must declare 202 with the response
schema (and no generic 200).
"""

from __future__ import annotations

import json
from typing import Any

from azure_functions_openapi import (
    clear_openapi_registry,
    get_openapi_json,
    scan_endpoint_metadata,
)
import pytest

from tests._isolation import load_example_module

CASES = [
    ("ai-and-agents/durable_ai_pipeline", "/api/pipeline/start", "PipelineStartResponse"),
    (
        "scheduled-and-background/durable_timer_reminder",
        "/api/reminders/start",
        "ReminderAccepted",
    ),
    ("messaging-and-pubsub/claim_check_pattern", "/api/claim-check/enqueue", "ClaimCheckAccepted"),
    (
        "orchestration-and-workflows/durable_singleton_monitor",
        "/api/monitor/start",
        "MonitorStatus",
    ),
]


@pytest.mark.parametrize(("example", "path", "model"), CASES)
def test_starter_declares_202_with_response_schema(example: str, path: str, model: str) -> None:
    clear_openapi_registry()
    module = load_example_module(example)
    scan_endpoint_metadata(module.app)
    spec: dict[str, Any] = json.loads(get_openapi_json())

    responses = spec["paths"][path]["post"]["responses"]

    assert "202" in responses
    assert "200" not in responses
    schema = responses["202"]["content"]["application/json"]["schema"]
    if "$ref" in schema:
        schema = spec["components"]["schemas"][schema["$ref"].split("/")[-1]]
    assert schema.get("title") == model
    assert schema["properties"]
