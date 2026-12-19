# APIM Function Backend

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/apis-and-ingress/apim-function-backend/)

HTTP-triggered Azure Functions backend intended to sit behind Azure API Management policies for auth, rate limiting, and caching.

## Prerequisites

- Python 3.11+
- Azure Functions Core Tools v4
- Optional Azure API Management instance for front-door policy enforcement

## Run Locally

```bash
cd examples/apis-and-ingress/apim_function_backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Deployed Infrastructure

`main.bicep` and `main.tf` create the Function App and an **empty** API
Management instance (Consumption tier). They do not create an API, backend,
operation or policy, so APIM does not forward any traffic until you add them.
The Function App stays publicly reachable with anonymous HTTP auth. APIM
policies (JWT checks, rate limits, caching) only protect callers that go
through APIM, so a caller can bypass them by calling the function hostname
directly. Before relying on APIM for access control, require a function key
that only APIM sends (change the app's `http_auth_level` to `FUNCTION` and add
the key in an APIM backend policy) or put App Service Authentication in front
of the function.

## Expected Output

- `GET /api/catalog/{item_id}` returns backend metadata plus APIM forwarding headers.
- `GET /api/catalog/health` provides a simple probe for APIM backend health checks. The Functions host
  resolves overlapping routes in function-name order, so the `catalog_health` function is named to sort
  before `get_catalog_item`; otherwise `health` would be treated as an item id.

## Inspect the OpenAPI contract

From this recipe directory, after installing its dependencies:

```bash
python - <<'PYTHON'
from azure_functions_openapi import get_openapi_json
from function_app import app

print(get_openapi_json(title="Cookbook recipe", version="1.0.0", app=app))
PYTHON
```

No Functions host or OpenAPI HTTP route is needed. The `GET /api/catalog/{item_id}` response `200` uses `CatalogResponse`, with `item_id`, `routed_by`, `correlation_id`, and `cache_status`.
