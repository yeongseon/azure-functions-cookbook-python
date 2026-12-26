# Toolkit composition and decorator order

Start from the [DB Input and Output Bindings recipe](../patterns/data-and-pipelines/db-input-output.md)
when one HTTP request needs correlated logs, typed input and a database write.
This page explains the boundaries **between** packages, not their individual APIs.
Copy the [complete runnable app](https://github.com/yeongseon/azure-functions-cookbook-python/tree/main/examples/data-and-pipelines/db_input_output),
not an isolated decorator stack.

## Representative request flow

```mermaid
flowchart TD
    HTTP[HTTP client] --> F[Functions route]
    F --> L[Logging context]
    L --> V[Validate request]
    V -->|inject body| W[DB wrapper: inject out]
    W --> H[Handler: out.set and response]
    H --> D[DB wrapper: flush to database]
    D --> R[Return 201 response]
```

This maps to `create_item` in `examples/data-and-pipelines/db_input_output/function_app.py`.
The handler stages a row with `out.set`; the DB wrapper writes it after the
handler returns, before the response reaches the caller. A DB failure is not
a successful 201. Invalid input bypasses the handler and the write.
The GET route uses an injected reader to query the same table.

OpenAPI reads route/model metadata on a **separate documentation path**:

```mermaid
flowchart TD
    M[Route and model metadata] -. discovery .-> O[OpenAPI document]
```

It is
not request validation middleware or a required network hop. The example does
not register a Swagger UI route; in-process discovery verifies its document.
Scaffold and doctor are development/diagnostic tools, not mandatory request hops.

Diagrams follow Material's light/slate palette through the site's Mermaid initializer,
including when the palette changes, with no hard-coded light fills. The
top-to-bottom flow keeps node labels readable on phones.

## Ordering by scenario

Read orders below **top to bottom in source** (outermost first). Python applies
decorators bottom-up at definition time; request wrappers execute from outside in.

| Scenario | Pairwise requirement and injected parameters | Runnable evidence |
| --- | --- | --- |
| HTTP validation | Functions binding decorators, including `@app.route`, above `@validate_http`. Validation injects the configured `body` or `path`; putting it above a binding raises at import time. | [Composition cases P1/P2 and N1](https://github.com/yeongseon/azure-functions-cookbook-python/blob/main/tests/test_decorator_composition_conformance.py) |
| Correlated validation errors | `@with_context` above `@validate_http` so the context surrounds short-circuit validation responses as well as successful calls. Keep the literal worker-visible `context` parameter. | [Worker context fixtures](https://github.com/yeongseon/azure-functions-cookbook-python/blob/main/tests/test_worker_context_injection.py) |
| Validated DB output | `@validate_http` above `@db.output`. Validation supplies `body`; DB supplies `out: DbOut`, hidden from the worker signature. Reversing this is not a supported recipe order (the 0.9.0 positional-forwarding failure is documented in the recipe). | [Composition cases P3/P4](https://github.com/yeongseon/azure-functions-cookbook-python/blob/main/tests/test_decorator_composition_conformance.py) |
| OpenAPI plus validation | With app scanning, keep `@app.route` outside the runtime wrappers; `@openapi` can sit above or below validation when discovery reads the final app. Explicit path/method metadata is another route-discovery mode, not permission to move validation above SDK bindings. Do not supply conflicting request models. | [Endpoint discovery](https://github.com/yeongseon/azure-functions-cookbook-python/blob/main/tests/test_openapi_endpoint_convergence.py), composition N3 |
| Signed GitHub webhook | Verify HMAC over `req.get_body()` **before** JSON parsing or model validation. This recipe checks the signature inside its handler and deliberately has no `@validate_http`; do not add an outer body parser that rejects before signature verification. | [Actual handler](https://github.com/yeongseon/azure-functions-cookbook-python/blob/main/examples/apis-and-ingress/webhook_github/app/functions/webhook.py), [signature fixtures](https://github.com/yeongseon/azure-functions-cookbook-python/blob/main/examples/apis-and-ingress/webhook_github/tests/test_webhook.py) |

The DB recipe's successful source order is:

1. `@app.route(route="items", methods=["POST"])`
2. `@openapi(summary="Create item", tags=["items"])`
3. `@with_context`
4. `@validate_http(body=ItemCreate, response_model=ItemResponse, status_code=201)`
5. `@db.output("out", url="%DB_URL%", table="items")`
6. `create_item(req, body, out, context)`

The worker-facing callable exposes only `req` and `context`. There is no new
convenience decorator: keeping each layer visible preserves signature and auth
behavior and makes early-return paths inspectable.

## What was actually verified

On 2026-12-07, the existing composition, endpoint-discovery and DB-schema fixtures
were run against published PyPI distributions in a fresh Python 3.11 environment:
OpenAPI **0.32.1**, validation **0.18.0**, logging **0.16.0**, DB **0.9.1**.
The DB fixture calls the real recipe against a temporary SQLite table and checks
the inserted row, HTTP 201 and `/api/items` POST metadata. Other fixtures check
400/422 with no write and the worker-visible signature. The signed-webhook check
distinguishes an unsigned malformed body (401) from a correctly signed malformed
body (400), without contacting GitHub or Azure.

These are **in-process checks**, not a new `host-tested` compatibility record or
an upgrade to a recipe's declared verification level. Use the existing classifications:

- **Combination evidence:** `declared`, `installed`, `host-tested` in
  [Compatibility evidence](../compatibility.md), with versions and CI-run links.
  An ad-hoc local fixture run does not create an `installed` CI row.
- **Recipe evidence:** `docs`, `unit`, `func-host`, `azure` in each `recipe.yaml`;
  see [Stability and compatibility](../stability-and-compatibility.md).
  Only required recipe jobs justify that level; none currently proves deployed Azure behavior.

Do not read a dependency declaration, import, mock, SQLite result or green docs
build as production certification. The compatibility page's stale-evidence
warning remains relevant; this run does not refresh its recorded CI history.

The full repository suite on the same environment was **not green**: three
LangGraph producer/consumer schema cases failed with the published adapter
0.17.0 (tracked in [#563](https://github.com/yeongseon/azure-functions-cookbook-python/issues/563)).
The representative DB/validation flow above passed; do not generalize
that result to a verified latest-version combination for the entire toolkit.

## Add the toolkit to an existing HTTP app

Start with a handwritten Azure Functions app and keep the route, auth level,
and success response unchanged as you add Validation, OpenAPI, and Logging.
This database-free orders example uses a stage flag only to let you compare
each step in a fresh Python process; an existing app can apply the wrappers
directly instead.

In an empty scratch directory with Python 3.12, save these published pins as
`requirements.txt`:

```text
azure-functions==1.26.0
azure-functions-validation==0.18.1
azure-functions-openapi==0.32.2
azure-functions-logging==0.16.0
pydantic==2.14.4
```

Install the app dependencies and the two offline verification tools:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt azure-functions-doctor==0.23.1 openapi-spec-validator==0.9.0
```

Save as `function_app.py`. Stage 0 is the original SDK handler. Stage 1 uses
Validation below the route to inject the typed body. Stage 2 adds OpenAPI
metadata and registers the docs handlers. Stage 3 logs the accepted order
without changing the response.

```python
"""Small hand-written existing app; stage flags are for offline verification."""
import io
import json
import logging
import os

import azure.functions as func
from pydantic import BaseModel

app = func.FunctionApp()
stage = int(os.environ.get("TEST_TOOLKIT_STAGE", "3"))

class Order(BaseModel):
    item: str
    quantity: int

class OrderResult(BaseModel):
    item: str
    quantity: int

def render_order(order):
    result = {"item": order["item"], "quantity": order["quantity"]}
    return func.HttpResponse(json.dumps(result), mimetype="application/json")

def create_order(req: func.HttpRequest, body: Order | None = None) -> func.HttpResponse:
    if stage == 3:
        logger.info("Order accepted", extra={"event_name": "order.accepted"})
    return render_order(req.get_json() if body is None else body.model_dump())

handler = create_order
if stage >= 1:
    from azure_functions_validation import validate_http
    handler = validate_http(body=Order)(handler)

handler = app.route(route="orders", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)(handler)
if stage >= 2:
    from azure_functions_openapi import openapi, register_openapi_routes
    handler = openapi(summary="Create an order", requests=Order, responses=OrderResult)(handler)
    register_openapi_routes(app, title="Existing Orders API", version="1.0.0", auth_level=func.AuthLevel.FUNCTION)
if stage == 3:
    from azure_functions_logging import get_logger, setup_logging
    setup_logging(format="json", logger_name="scenario_b")
    sink = io.StringIO()
    for h in logging.getLogger("scenario_b").handlers:
        if isinstance(h, logging.StreamHandler):
            h.setStream(sink)
    logger = get_logger("scenario_b")
```

Save as `verify.py`. This calls SDK-registered handlers directly; it does
not open a listener or make HTTP requests.

```python
import json
import azure.functions as f
from openapi_spec_validator import validate
import function_app as mod

functions = {x.get_trigger().get_dict_repr()["route"]: x for x in mod.app.get_functions()}
def post(payload):
    return f.HttpRequest("POST", "http://localhost/api/orders", headers={"Content-Type":"application/json"},
                         body=json.dumps(payload).encode())
order = functions["orders"].get_user_function()
resp = order(post({"item":"notebook","quantity":2}))
assert resp.status_code == 200 and json.loads(resp.get_body()) == {"item":"notebook","quantity":2}
print("stage", mod.stage, "valid", resp.status_code, resp.get_body().decode())
assert functions["orders"].get_trigger().get_dict_repr()["authLevel"] == f.AuthLevel.FUNCTION
if mod.stage:
    missing = order(post({"item":"notebook"}))
    err = json.loads(missing.get_body())
    assert missing.status_code == 422 and err["detail"][0]["loc"] == ["body","quantity"]
    print("invalid",missing.status_code,missing.get_body().decode())
if mod.stage >= 2:
    spec = functions["openapi.json"].get_user_function()(f.HttpRequest("GET","http://localhost/api/openapi.json",body=b""))
    assert spec.status_code == 200
    doc = json.loads(spec.get_body())
    validate(doc)
    operation = doc["paths"]["/api/orders"]["post"]
    assert operation["requestBody"]["required"] and "200" in operation["responses"]
    print("schema",doc["openapi"],sorted(doc["paths"]),sorted(operation["responses"]))
if mod.stage == 3:
    entries = [json.loads(line) for line in mod.sink.getvalue().splitlines()]
    matches = [e for e in entries if e.get("event_name") == "order.accepted" or
               e.get("extra",{}).get("event_name") == "order.accepted"]
    assert len(matches) == 1, entries
    print("logging", matches[0]["level"], matches[0]["message"], "event_name=order.accepted")
```

```bash
for stage in 0 1 2 3; do
  TEST_TOOLKIT_STAGE=$stage python verify.py
done
```

Every stage returns `200` with `{"item":"notebook","quantity":2}` (JSON
whitespace may differ). Stages 1–3 return `422` for missing `body.quantity`.
Stages 2–3 return a valid OpenAPI 3.1.0 document for `POST /api/orders` with
`200`, `400`, and `422` responses. Stage 3 records a JSON log with
`event_name=order.accepted`; the HTTP response is unchanged.

Now give Doctor an incorrect config version, observe the diagnostic, and
apply the suggested fix:

```bash
printf '%s\n' '{"IsEncrypted":false,"Values":{"FUNCTIONS_WORKER_RUNTIME":"python"}}' > local.settings.json
printf '%s\n' '{"version":"1.0"}' > host.json
azure-functions-doctor doctor --path . --profile minimal --target-python 3.12 --format json
# Expected exit 1: check_host_json_version fails and suggests 2.0.
printf '%s\n' '{"version":"2.0"}' > host.json
azure-functions-doctor doctor --path . --profile minimal --target-python 3.12 --format json
# Expected exit 0: check_host_json_version passes.
```

Verified with Python 3.12.16 and the published pins above. Function-key auth
is checked in SDK binding metadata only. The exercise does not verify actual
key enforcement, live Functions Host indexing or routing, telemetry under
Azure, Swagger UI in a browser, or deployment.

## Before production

Keep the recipe's Function-key auth setting; a direct Python call does not test
host authentication. Configure the database and create its schema explicitly.
Decide transaction, idempotency, retry and connection-pooling requirements for
your workload; a successful SQLite insert proves none of the cloud-specific paths.
Follow the [Production upgrade path](production-upgrade-path.md) for identity,
telemetry and deployment decisions, and the linked package repositories for API detail.
