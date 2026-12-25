from __future__ import annotations

import json
import sys
from types import ModuleType
from typing import cast
from unittest.mock import Mock

import azure.functions as func
import pytest

from tests._isolation import load_example_module


def _invoke(module: ModuleType, route: str, message: str) -> dict[str, str]:
    handler = next(
        function.get_user_function()
        for function in module.app.get_functions()
        if function.get_function_name() == route
    )
    req = func.HttpRequest(
        method="POST",
        url="http://localhost/api/fixture",
        headers={"Content-Type": "application/json"},
        body=json.dumps({"message": message, "thread_id": "fixture"}).encode(),
    )
    response = handler(req=req, context=None)
    assert response.status_code == 200
    return cast(dict[str, str], json.loads(response.get_body()))


@pytest.mark.parametrize(
    ("recipe", "route", "message", "expected"),
    [
        ("langgraph_agent", "invoke_agent", "hello", {"response": "Agent received: hello"}),
        (
            "langgraph_tool_use",
            "invoke_tool_agent",
            "12 * 3",
            {"response": "36.0", "tool_used": "calculator"},
        ),
    ],
)
def test_http_route_executes_the_compiled_graph(
    monkeypatch: pytest.MonkeyPatch,
    recipe: str,
    route: str,
    message: str,
    expected: dict[str, str],
) -> None:
    module = load_example_module(f"ai-and-agents/{recipe}")
    invoke = Mock(wraps=module.graph.invoke)
    monkeypatch.setattr(module.graph, "invoke", invoke)

    assert _invoke(module, route, message) == {**expected, "thread_id": "fixture"}
    invoke.assert_called_once()


@pytest.mark.parametrize(
    ("message", "tool", "response"),
    [
        ("a well-known fact", "none", "No tool matched; echoing: a well-known fact"),
        ("sometimes I wonder", "none", "No tool matched; echoing: sometimes I wonder"),
        ("-5 - -2", "calculator", "-3.0"),
        ("2e-3 * 1", "calculator", "0.002"),
        ("1e308 * 2", "calculator", "operands and result must be finite"),
        ("INF + 1", "calculator", "operands and result must be finite"),
        ("ınf + 1", "none", "No tool matched; echoing: ınf + 1"),
        ("12 * 3", "calculator", "36.0"),
    ],
)
def test_tool_route_requires_eligible_input(message: str, tool: str, response: str) -> None:
    module = load_example_module("ai-and-agents/langgraph_tool_use")
    assert _invoke(module, "invoke_tool_agent", message) == {
        "response": response,
        "tool_used": tool,
        "thread_id": "fixture",
    }


def test_tool_route_keeps_the_time_tool() -> None:
    module = load_example_module("ai-and-agents/langgraph_tool_use")
    payload = _invoke(module, "invoke_tool_agent", "What time is it?")
    assert payload["tool_used"] == "time"
    assert payload["response"].endswith("+00:00")


@pytest.mark.parametrize(
    ("recipe", "route", "message", "expected"),
    [
        ("langgraph_agent", "invoke_agent", "hello", {"response": "Agent received: hello"}),
        (
            "langgraph_tool_use",
            "invoke_tool_agent",
            "1 + 2",
            {"response": "3.0", "tool_used": "calculator"},
        ),
    ],
)
def test_http_route_retains_the_fallback_without_a_graph(
    monkeypatch: pytest.MonkeyPatch,
    recipe: str,
    route: str,
    message: str,
    expected: dict[str, str],
) -> None:
    module = load_example_module(f"ai-and-agents/{recipe}")
    monkeypatch.setitem(sys.modules, "langgraph.graph", None)
    graph = module.build_graph()
    assert graph is None
    monkeypatch.setattr(module, "graph", graph)
    assert _invoke(module, route, message) == {**expected, "thread_id": "fixture"}


def test_calculator_rejects_a_non_expression() -> None:
    module = load_example_module("ai-and-agents/langgraph_tool_use")
    assert module.calculator_tool("3 + 4 * 2") == "could not parse operands"
