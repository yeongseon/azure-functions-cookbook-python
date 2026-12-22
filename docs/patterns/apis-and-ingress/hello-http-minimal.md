# Hello HTTP Minimal

> **Trigger**: HTTP | **State**: stateless | **Delivery**: client-controlled requests | **Difficulty**: beginner

Run the existing [Hello HTTP Minimal example](https://github.com/yeongseon/azure-functions-cookbook-python/tree/main/examples/apis-and-ingress/hello_http_minimal#run-locally)
first, then use this page to understand its implementation.

## Packages and Verification

The only runtime dependency is the official `azure-functions>=1.21.0` SDK;
no optional toolkit library is required. See the
[SDK reference](https://learn.microsoft.com/python/api/azure-functions/azure.functions)
and [Python developer guide](https://learn.microsoft.com/azure/azure-functions/functions-reference-python).

The example's `recipe.yaml` declares `verification: func-host`: the required
host-smoke matrix starts the local Functions host. This does not verify Azure
deployment, cloud authentication or production readiness. See
[verification levels](../../stability-and-compatibility.md#terms)
for the scope of each label.

## Overview
This recipe documents the smallest practical HTTP-triggered Azure Function in `examples/apis-and-ingress/hello_http_minimal/`.
It has one `FunctionApp`, one registered Blueprint route, one handler, and one string response.

Use it as a baseline when you want to validate your local Functions setup,
teach trigger fundamentals,
or start a new service with minimal moving parts.

Because the endpoint is anonymous and stateless,
it is ideal for quick smoke tests,
health-style responses,
and demos.

## When to Use
- You need a first Azure Functions endpoint to prove local and CI runtime health.
- You want a starter pattern for a simple GET API with query-string input.
- You need a minimal reproducible example before adding bindings, auth, or state.

## When NOT to Use
- You need authenticated or tenant-aware access control.
- You need complex routing, body validation, or CRUD-style API behavior.
- You need durable state, background processing, or long-running work.

## Architecture
```mermaid
flowchart LR
    client[Client]
    route["GET /api/hello"]
    fn["hello(req)"]
    response[Plain text greeting]

    client --> route --> fn --> response
```

## Behavior
```mermaid
sequenceDiagram
    participant Client
    participant Function as Azure Function

    Client->>Function: GET /api/hello?name=Ada
    Function->>Function: Read req.params.get("name", "World")
    Function-->>Client: 200 OK\nHello, Ada!
```

## Project Structure
```text
examples/apis-and-ingress/hello_http_minimal/
├── function_app.py
├── app/
│   ├── core/logging.py
│   ├── functions/http.py
│   └── services/hello_service.py
├── host.json
├── local.settings.json.example
├── pyproject.toml
└── README.md
```

## Implementation
The entrypoint configures standard-library logging and registers the HTTP
Blueprint. These snippets include the actual example files rather than a
separate implementation to copy and maintain.

```python
--8 < --"examples/apis-and-ingress/hello_http_minimal/function_app.py"
```

`app/functions/http.py` owns the route and query-string fallback:

```python
--8 < --"examples/apis-and-ingress/hello_http_minimal/app/functions/http.py"
```

`app/services/hello_service.py` builds the response text:

```python
--8 < --"examples/apis-and-ingress/hello_http_minimal/app/services/hello_service.py"
```

Important details:

- `methods=["GET"]` narrows this function to read-style requests.
- `auth_level=func.AuthLevel.ANONYMOUS` means no key is required.
- `req.params.get("name", "World")` ensures deterministic output even without query input.
- The response body is plain text, so no JSON serialization helper is needed.
- Route value `"hello"` becomes `/api/hello` under default host configuration.

Request behavior examples:

```text
GET /api/hello              -> Hello, World!
GET /api/hello?name=Ada     -> Hello, Ada!
GET /api/hello?name=Linus   -> Hello, Linus!
```

Local testing commands:

```bash
curl "http://localhost:7071/api/hello"
curl "http://localhost:7071/api/hello?name=Ada"
```

## Run Locally
Follow the example README's
[local run instructions](https://github.com/yeongseon/azure-functions-cookbook-python/tree/main/examples/apis-and-ingress/hello_http_minimal#run-locally)
for prerequisites, recipe-only installation, settings, Azurite and host startup.
That is the canonical setup path; no cookbook package installation or Azure
account is needed. The supplied local settings select Azurite, so start it before
the host rather than relying on a storage-free startup path.

## Expected Output
```text
Functions:

    hello: [GET] http://localhost:7071/api/hello

HTTP response body:
Hello, Ada!
```

After startup, send `GET /api/hello?name=Ada` with the curl command above or a
browser. Expect HTTP `200` and `Hello, Ada!`; without the query parameter, expect
`Hello, World!`. Host log timestamps and request identifiers vary.

## Production Considerations
- Scaling: HTTP triggers scale with request volume; keep handlers lightweight and CPU-bound work short.
- Retries: HTTP clients should own retry strategy with backoff because failed requests are not auto-replayed by trigger.
- Idempotency: For read endpoints this is straightforward, but still avoid side effects in GET handlers.
- Observability: Add request correlation IDs and structured logs if this endpoint evolves beyond a toy example.
- Security: Avoid anonymous access for sensitive routes; move to `FUNCTION` or upstream auth when needed.

## Related Links

- [Azure Functions HTTP trigger](https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-http-webhook-trigger)
- [HTTP Routing Query Body](./http-routing-query-body.md)
- [HTTP Auth Levels](./http-auth-levels.md)
- [Queue Producer](../messaging-and-pubsub/queue-producer.md)
