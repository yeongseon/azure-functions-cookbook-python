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

## Before production

Keep the recipe's Function-key auth setting; a direct Python call does not test
host authentication. Configure the database and create its schema explicitly.
Decide transaction, idempotency, retry and connection-pooling requirements for
your workload; a successful SQLite insert proves none of the cloud-specific paths.
Follow the [Production upgrade path](production-upgrade-path.md) for identity,
telemetry and deployment decisions, and the linked package repositories for API detail.
