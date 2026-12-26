# APIM Function Backend

> **Trigger**: HTTP | **Guarantee**: at-most-once | **Complexity**: intermediate

## Overview
The `examples/apis-and-ingress/apim_function_backend/` recipe treats Azure Functions as an application backend behind Azure API Management. APIM becomes the policy enforcement and ingress layer for rate limiting, JWT validation, response caching, and request enrichment, while the function focuses on business logic.

This split is useful when many APIs need a consistent gateway posture. The sample function reads APIM forwarding headers such as correlation ID and cache status, documents the HTTP contract with `@openapi`, and validates the path contract with `@validate_http`.

## When to Use
- You want Functions behind a centralized API gateway.
- Cross-cutting concerns like JWT checks or quotas belong in APIM policies.
- Backend handlers should stay small and focused on business logic.

## When NOT to Use
- The API is internal-only and does not need gateway features.
- Gateway latency and cost outweigh the benefits.
- You need websocket or streaming behavior that fits another ingress better.

## Architecture
```mermaid
flowchart LR
    client[API client] --> apim[Azure API Management]
    apim -->|validated + rate-limited request| fn[Function backend]
    fn --> apim
    apim --> client
    fn --> logs[Structured logs + correlation IDs]
```

## Behavior
```mermaid
sequenceDiagram
    participant Client
    participant APIM
    participant Function

    Client->>APIM: GET /catalog/42 with JWT
    APIM->>APIM: Apply policies (JWT, cache, rate limit)
    APIM->>Function: Forward request + headers
    Function-->>APIM: Catalog response
    APIM-->>Client: Final response
```

## Implementation
The HTTP handler uses the canonical decorator order and returns a typed response model that includes APIM context headers.

```python
@app.route(route="catalog/{item_id}", methods=["GET"])
@openapi(summary="APIM-backed function backend", tags=["Ingress"], route="/api/catalog/{item_id}", method="get")
@with_context
@validate_http(path=CatalogPath, response_model=CatalogResponse)
def get_catalog_item(req: func.HttpRequest, path: CatalogPath, context: func.Context) -> CatalogResponse:
    ...
```

The sample logs `routed_by`, `correlation_id`, and `cache_status` through `azure-functions-logging`, which mirrors the metadata APIM often injects during policy execution.

## Inspect the OpenAPI contract

Use the [recipe’s Python command](https://github.com/yeongseon/azure-functions-cookbook-python/tree/main/examples/apis-and-ingress/apim_function_backend#inspect-the-openapi-contract) to print the document without starting the host.

## Run Locally
1. `cd examples/apis-and-ingress/apim_function_backend`
2. Create and activate a virtual environment.
3. `pip install -e ".[dev]"`
4. Copy `local.settings.json.example` to `local.settings.json`.
5. Run `func start`.
6. Call `GET /api/catalog/{item_id}` directly or front it with APIM in Azure.

## Expected Output
```text
Handled APIM backend request
```

!!! note "Log format under the Functions host"
    Application log lines are JSON objects (the recipe passes `functions_formatter=JsonFormatter()` to `setup_logging`), and the catalog fields are passed separately in the logger’s `extra` object. `with_context` adds `invocation_id` and `function_name`, so a line can be matched to the host's `Executing 'Functions.<name>'` line for the same invocation.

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

## Production Considerations
- Policy ownership: keep auth, quotas, and cache behavior versioned with APIM config.
- Correlation: propagate APIM correlation IDs into application logs and traces.
- Backend auth: require managed identity or function keys between APIM and Functions when appropriate.
- Caching: cache only safe GET responses and align TTLs with backend freshness.
- Error contracts: standardize APIM-transformed errors so clients see consistent envelopes.

## Related Links
- [Azure API Management overview](https://learn.microsoft.com/en-us/azure/api-management/api-management-key-concepts)
- [Import Azure Functions as APIs in API Management](https://learn.microsoft.com/en-us/azure/api-management/import-function-app-as-api)
- [Policies in Azure API Management](https://learn.microsoft.com/en-us/azure/api-management/api-management-howto-policies)
