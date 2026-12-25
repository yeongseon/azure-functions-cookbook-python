"""Tool-use LangGraph agent on Azure Functions.

The third langgraph cookbook pattern (after ``langgraph_agent`` = chat and
``langgraph_rag_agent`` = retrieval): a reasoning node inspects the message and
conditionally routes to a callable **tool** (a calculator or a time lookup)
before returning. This shows LangGraph conditional edges wired to tools while
staying inside the Azure Functions ``azure-functions-langgraph`` adapter.

The family packages are hard dependencies so API drift fails during import.
"""

from __future__ import annotations

import math
import operator
import re
import uuid
from datetime import UTC
from typing import Any

import azure.functions as func
from azure_functions_langgraph import LangGraphApp
from azure_functions_logging import JsonFormatter, get_logger, setup_logging, with_context
from azure_functions_openapi import openapi
from azure_functions_validation import validate_http
from pydantic import BaseModel

_langgraph_app = LangGraphApp()
setup_logging(format="json", functions_formatter=JsonFormatter())
logger = get_logger(__name__)


app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


class InvokeRequest(BaseModel):
    message: str
    thread_id: str | None = None


class InvokeResponse(BaseModel):
    response: str
    tool_used: str
    thread_id: str


# --- Tools -----------------------------------------------------------------
_NUMBER = r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?"
_OPERAND = rf"[+-]?(?:{_NUMBER}|(?ai:inf(?:inity)?|nan))"
_EXPRESSION = re.compile(rf"({_OPERAND})\s*([+*-])\s*({_OPERAND})")
_TIME_WORD = re.compile(r"\btime\b", re.IGNORECASE)
_OPERATIONS = {"+": operator.add, "-": operator.sub, "*": operator.mul}


def calculator_tool(expression: str) -> str:
    """Evaluate one binary arithmetic operation on finite operands."""
    match = _EXPRESSION.fullmatch(expression.strip())
    if match is None:
        return "could not parse operands"

    left, symbol, right = match.groups()
    left_value, right_value = float(left), float(right)
    result = _OPERATIONS[symbol](left_value, right_value)
    if not all(math.isfinite(value) for value in (left_value, right_value, result)):
        return "operands and result must be finite"
    return str(result)


def time_tool(_query: str) -> str:
    """Return the current UTC time."""
    from datetime import datetime

    return datetime.now(UTC).isoformat()


def _select_tool(message: str) -> tuple[str, str]:
    """Route the message to a tool; return (tool_name, tool_output)."""
    if _EXPRESSION.fullmatch(message.strip()):
        return "calculator", calculator_tool(message)
    if _TIME_WORD.search(message):
        return "time", time_tool(message)
    return "none", f"No tool matched; echoing: {message}"


def build_graph() -> Any:
    """Build a LangGraph with a reasoning node that routes to tools."""
    try:
        from typing import TypedDict

        from langgraph.graph import END, StateGraph

        class ToolState(TypedDict):
            message: str
            tool_used: str
            response: str

        def reason_node(state: ToolState) -> ToolState:
            tool_name, output = _select_tool(state["message"])
            logger.info("Tool routed", extra={"tool": tool_name})
            return {"tool_used": tool_name, "response": output}  # type: ignore[return-value]

        graph = StateGraph(ToolState)
        graph.add_node("reason", reason_node)
        graph.set_entry_point("reason")
        graph.add_edge("reason", END)
        return graph.compile()
    except ImportError:
        logger.warning("langgraph not installed, using in-process tool routing")
        return None


graph = build_graph()
if graph is not None:
    _langgraph_app.register(graph=graph, name="langgraph_tool_use")


@app.route(route="agent/tool", methods=["POST"])
@openapi(
    summary="Invoke tool-use LangGraph agent",
    tags=["agent"],
)
@with_context
@validate_http(body=InvokeRequest, response_model=InvokeResponse)
def invoke_tool_agent(
    req: func.HttpRequest, body: InvokeRequest, context: func.Context
) -> func.HttpResponse:
    thread_id = body.thread_id or str(uuid.uuid4())
    if graph is not None:
        result = graph.invoke({"message": body.message})
        tool_name, output = result["tool_used"], result["response"]
    else:
        tool_name, output = _select_tool(body.message)
    logger.info("Invoking tool agent", extra={"thread_id": thread_id, "tool": tool_name})
    payload = InvokeResponse(response=output, tool_used=tool_name, thread_id=thread_id)
    return func.HttpResponse(
        body=payload.model_dump_json(),
        mimetype="application/json",
    )
