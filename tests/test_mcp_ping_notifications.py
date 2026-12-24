"""Regression tests for #613: ping and notification handling in the MCP recipe."""

from __future__ import annotations

from typing import Any

import pytest

from tests._isolation import load_example_module

EXAMPLE_PATH = "ai-and-agents/mcp_server_example"


def _handle(body: dict[str, Any]) -> Any:
    load_example_module(EXAMPLE_PATH)
    from app.services.mcp_service import handle_mcp_request

    return handle_mcp_request(body)


def test_ping_returns_an_empty_result() -> None:
    assert _handle({"jsonrpc": "2.0", "id": 10, "method": "ping"}) == (
        {"jsonrpc": "2.0", "id": 10, "result": {}},
        200,
    )


@pytest.mark.parametrize("method", ["notifications/cancelled", "tools/list", "ping", "unknown"])
def test_messages_without_an_id_get_no_response(method: str) -> None:
    assert _handle({"jsonrpc": "2.0", "method": method}) == (None, 202)


def test_explicit_null_id_is_still_a_request() -> None:
    response, status = _handle({"jsonrpc": "2.0", "id": None, "method": "ping"})

    assert status == 200
    assert response is not None
