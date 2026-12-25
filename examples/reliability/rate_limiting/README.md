# Rate Limiting / Throttle

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/reliability/rate-limiting-throttle/)

This recipe shows an HTTP-triggered Azure Function using an in-memory token bucket to throttle
requests and return `429 Too Many Requests` when the local bucket is empty.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)

## Behavior

- each request consumes one token from the bucket
- tokens refill continuously at `RATE_LIMIT_REFILL_PER_SECOND`
- the bucket cannot grow past `RATE_LIMIT_CAPACITY`
- when no token is available, the function returns `429` and a `Retry-After` header

## Run locally

```bash
cd examples/reliability/rate_limiting
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Try it

Consume available tokens:

```bash
for i in 1 2 3 4 5; do
  curl "http://localhost:7071/api/rate-limit?client_id=demo"
  printf "\n"
done
```

Trigger throttling:

```bash
curl -i "http://localhost:7071/api/rate-limit?client_id=demo"
```

Wait for refill, then try again:

```bash
sleep 2
curl "http://localhost:7071/api/rate-limit?client_id=demo"
```

## Expected Output

Recorded with `func start` on a local host. The first five requests return `200` while `remaining_tokens` counts down. The sixth, sent
immediately, returns `429` with `Retry-After: 1`:

```json
{"message":"Rate limit exceeded.","client_id":"demo","allowed":false,"limit":5.0,"refill_rate_per_second":1.0,"remaining_tokens":0.06,"retry_after_seconds":0.94}
```

Token counts depend on timing. After two seconds the request succeeds again.

## Notes

- This sample uses one in-memory bucket for readability, so limits are per-process rather than shared.
- All callers in a process share that bucket. `client_id` is only echoed and logged; it does not
  give each client its own limit.
- For production, move the counter to Redis, Durable Entities, Cosmos DB, or Azure API Management when limits must be consistent across instances.
- For gateway-level throttling patterns, see [API Management flexible throttling](https://learn.microsoft.com/en-us/azure/api-management/api-management-sample-flexible-throttling).

## Inspect the OpenAPI contract

From this recipe directory, after installing its dependencies:

```bash
python - <<'PYTHON'
from azure_functions_openapi import get_openapi_json
from function_app import app

print(get_openapi_json(title="Cookbook recipe", version="1.0.0", app=app))
PYTHON
```

No Functions host or OpenAPI HTTP route is needed. The `GET /api/rate-limit` response `200` uses `RateLimitResponse`.
