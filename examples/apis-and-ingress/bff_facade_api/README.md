# BFF Facade API

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/apis-and-ingress/bff-facade-api/)

HTTP Backend-for-Frontend facade that aggregates multiple backend service calls into one client-facing response.

## What It Demonstrates

- HTTP-triggered Azure Function acting as a BFF ingress layer
- Canonical `@app.route` + `@openapi` + `@validate_http` decorator order
- Structured logging for aggregated requests
- Fan-out to profile, orders, and recommendations backends
- Response shaping into one frontend-friendly JSON payload

## Upstream Failures

The three backends are called one after another, each with its own
`BACKEND_TIMEOUT_SECONDS` limit. A timeout returns `504`; a connection error, an
error status or an unexpected body returns `502`. Both responses are JSON
(`{"error": "..."}`), and no partial dashboard is returned.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- Internet access to `httpbin.org` or replacement backend URLs

## Environment Variables

Copy `local.settings.json.example` to `local.settings.json` and adjust as needed. Every value has a
working default, so the sample runs against `httpbin.org` with no configuration.

| Setting | Required | Default | Purpose |
| --- | --- | --- | --- |
| `PROFILE_SERVICE_URL` | No | `https://httpbin.org/anything/profile` | Backend called for the `profile` fragment. |
| `ORDERS_SERVICE_URL` | No | `https://httpbin.org/anything/orders` | Backend called for the `orders` fragment. |
| `RECOMMENDATIONS_SERVICE_URL` | No | `https://httpbin.org/uuid` | Backend called for the `recommendations` fragment. |
| `BACKEND_TIMEOUT_SECONDS` | No | `5` | Per-backend HTTP timeout in seconds. |
| `AzureWebJobsStorage` | Yes | `UseDevelopmentStorage=true` | Functions runtime storage. Use Azurite locally. |
| `FUNCTIONS_WORKER_RUNTIME` | Yes | `python` | Required by the Functions host. |

The URLs are read once at module import, so changing them requires a host restart.

## Run Locally

```bash
cd examples/apis-and-ingress/bff_facade_api
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Example Request

```bash
curl "http://localhost:7071/api/dashboard?customer_id=cust-123&include_headers=true"
```

## Example Response

```json
{
  "customer_id": "cust-123",
  "profile": {
    "source": "profile",
    "path": "/anything/profile",
    "customer_id": "cust-123",
    "args": {
      "customer_id": "cust-123"
    },
    "echoed_headers": {
      "Host": "httpbin.org"
    }
  },
  "orders": {
    "source": "orders",
    "path": "/anything/orders",
    "customer_id": "cust-123",
    "args": {
      "customer_id": "cust-123"
    },
    "echoed_headers": {
      "Host": "httpbin.org"
    }
  },
  "recommendations": {
    "source": "recommendations",
    "request_id": "<uuid>",
    "customer_id": "cust-123"
  },
  "sources": ["profile", "orders", "recommendations"]
}
```

## Inspect the OpenAPI contract

From this recipe directory, after installing its dependencies:

```bash
python - <<'PYTHON'
from azure_functions_openapi import get_openapi_json
from function_app import app

print(get_openapi_json(title="Cookbook recipe", version="1.0.0", app=app))
PYTHON
```

No Functions host or OpenAPI HTTP route is needed. The `GET /api/dashboard` response `200` uses `DashboardResponse`.
