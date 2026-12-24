# MCP Server Example

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/ai-and-agents/mcp-server-example/)

This example hosts a manual Model Context Protocol (MCP) server on Azure Functions
using a standard HTTP trigger and JSON-RPC 2.0 messages.

The example does not use an MCP extension package. `function_app.py` registers
the HTTP blueprint; the route and protocol handling live in separate modules.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)

## What This Example Implements

- `initialize`: protocol handshake and server capabilities
- `notifications/initialized`: completes initialization with HTTP 202 and an empty body
- `ping`: returns an empty result
- any other message without an `id` is a notification: HTTP 202, empty body, nothing is run
- `tools/list`: returns available tools and JSON schemas
- `tools/call`: invokes a named tool with provided arguments

Included tools:

- `get_weather` (mock weather response)
- `calculate` (bounded AST arithmetic interpreter; no Python code execution)

### Input validation and calculator limits

Requests must be JSON objects with `jsonrpc: "2.0"`, a nonempty string `method`,
an optional string/finite-number/null `id` (not a boolean), and object `params`
when supplied. `tools/call` requires a nonempty string `name` and object
`arguments`. Both advertised input schemas are enforced before dispatch:
`get_weather` requires a string `location`; `calculate` requires a string
`expression`. Additional argument properties remain allowed, as in the schemas.

The calculator accepts decimal integers/floats, parentheses, spaces, unary
`+`/`-`, and binary `+`, `-`, `*`, `/` with normal precedence. It rejects every
other AST node/operator, including **all exponentiation** (`**`) and floor
division (`//`); scientific notation, underscores, names and calls are unsupported.
Limits are 256 characters **before trimming**, 64 AST nodes (including operator
nodes and the root), expression depth 16 (root operand depth 1), and absolute
value at most `10^12` for every literal, intermediate value and final result.
Non-finite results and division by zero are rejected. Length is bounded before
parsing, and depth is bounded before recursive evaluation.

Failures use JSON-RPC envelopes: parse errors `-32700`, invalid requests
`-32600`, and invalid params/arguments/calculator expressions `-32602` return
HTTP 400. Unknown methods/tools return `-32601` and HTTP 404. Errors contain
fixed messages rather than input or exception details. Protocol version
`2025-03-26` and the initialized notification's empty HTTP 202 are unchanged.

## Files

- `function_app.py`: registers `mcp_blueprint`.
- `app/functions/mcp.py`: defines the HTTP endpoint (`POST /api/mcp`).
- `app/services/mcp_service.py`: handles JSON-RPC requests and dispatches tools.
- `app/services/calculator.py`: evaluates supported arithmetic expressions.
- `host.json` and `local.settings.json.example`: host configuration and local settings template.
- `pyproject.toml` and `requirements.txt`: package and dependency declarations.
- `Makefile` and `tests/`: development commands and tests.
- `recipe.yaml`: Cookbook recipe metadata.
- `main.bicep` and `main.tf`: Azure infrastructure templates.

## Run Locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
func start
```

The endpoint is available at:

`http://localhost:7071/api/mcp`

## Test with curl

Use your local function key (for `auth_level=FUNCTION`).

### 1) Initialize

```bash
curl -s -X POST "http://localhost:7071/api/mcp?code=<FUNCTION_KEY>" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {}
  }'
```

### 2) Confirm initialization

After `initialize` succeeds, send the notification without an `id`. The server
acknowledges it with HTTP 202 and no JSON-RPC response body.

```bash
curl -i -X POST "http://localhost:7071/api/mcp?code=<FUNCTION_KEY>" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc": "2.0", "method": "notifications/initialized"}'
```

### 3) List tools

```bash
curl -s -X POST "http://localhost:7071/api/mcp?code=<FUNCTION_KEY>" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
  }'
```

### 4) Call a tool

```bash
curl -s -X POST "http://localhost:7071/api/mcp?code=<FUNCTION_KEY>" \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "calculate",
      "arguments": {"expression": "(2 + 3) * 4"}
    }
  }'
```

## Learn More

- Azure Functions docs: https://learn.microsoft.com/azure/azure-functions/
- Model Context Protocol overview on Microsoft Learn: https://learn.microsoft.com/azure/ai-foundry/model-context-protocol/
