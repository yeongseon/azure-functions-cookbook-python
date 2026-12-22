# Observability Tracing

> **Trigger**: HTTP | **State**: stateless | **Guarantee**: request-response | **Difficulty**: intermediate

## Overview
This recipe documents end-to-end request tracing in `examples/runtime-and-ops/observability_tracing/`.
It shows how an HTTP-triggered Azure Function can preserve correlation metadata,
emit structured logs,
and return trace headers that line up with Application Insights and OpenTelemetry-style propagation.

The Integration Matrix for this recipe is intentionally narrow: logging only.
Instead of introducing a separate telemetry SDK,
the function relies on Azure Functions runtime telemetry plus structured application logs.

## When to Use
- You need a simple HTTP recipe that preserves correlation across upstream and downstream calls.
- You want Application Insights-friendly request tracing without adding a large observability stack.
- You need structured logs that can be filtered by correlation ID or trace ID during incident response.

## When NOT to Use
- You need full custom span creation for many downstream dependencies inside one request path.
- You need message-based tracing across queues, topics, or event streams rather than request-response HTTP.
- You need a vendor-specific telemetry SDK pattern instead of Azure Functions runtime-native logging.

## Architecture
```mermaid
flowchart LR
    client[Client / upstream API] --> af[Azure Function\nHTTP trigger]
    af --> ai[Application Insights]
    ai --> dash[Tracing dashboard\nsearch + transaction view]
```

## Prerequisites
- Python 3.11+
- Azure Functions Core Tools v4
- Application Insights connection string for Azure-side telemetry validation
- Familiarity with HTTP headers such as `traceparent` and `x-correlation-id`

## Project Structure
```text
examples/runtime-and-ops/observability_tracing/
├── function_app.py
├── host.json
├── local.settings.json.example
├── pyproject.toml
└── README.md
```

## Implementation
The function accepts inbound correlation headers,
reuses them when present,
and generates safe defaults when they are missing.
It then logs request metadata as structured fields and echoes the correlation context back in the response.

```python
@app.route(route="trace-demo", methods=["GET", "POST"], auth_level=func.AuthLevel.ANONYMOUS)
@with_context
def trace_demo(req: func.HttpRequest, context: func.Context) -> func.HttpResponse:
    traceparent, trace_id, span_id, generated = _extract_or_create_traceparent(req)
    correlation_id = _extract_or_create_correlation_id(req)

    logger.info(
        "Received traced HTTP request.",
        extra={
            "correlation_id": correlation_id,
            "trace_id": trace_id,
            "span_id": span_id,
            "generated_traceparent": generated,
            "method": req.method,
            "path": urlsplit(req.url).path,  # never the query string
        },
    )
    logger.info("Emitted custom telemetry event.", extra={"telemetry_type": "custom_event", ...})

    return func.HttpResponse(
        body=json.dumps({"correlation_id": correlation_id, "traceparent": traceparent, ...}),
        mimetype="application/json",
        headers={"x-correlation-id": correlation_id, "traceparent": traceparent},
    )
```

Key behavior:

- `traceparent` is preserved if the caller already started a valid distributed trace; otherwise a new one is generated.
- `x-correlation-id` is reused only when it is printable ASCII of at most 128 characters; anything else (non-ASCII, control characters, too long) is replaced by a generated `corr-...` id, so a hostile header can no longer make the host return HTTP 500.
- `tracestate` is forwarded only together with a reused `traceparent`, and only when it is printable ASCII of at most 512 characters; a non-ASCII or longer value is dropped instead of being echoed into a response header.
- Log records carry `method` and the URL `path` but not the query string, because function keys (`?code=`) and personal data can appear there.
- OpenTelemetry-compatible tools can stitch the same request path via W3C trace context.
- Under the Functions host the recipe passes `functions_formatter=JsonFormatter()` to `setup_logging`, so each application log line is a JSON object. `correlation_id` and the other structured fields are under `extra`; `with_context` adds `invocation_id` and `function_name` at the top level. The logging package stores the recipe's `trace_id` and `span_id` extras as `extra_trace_id` and `extra_span_id` because they collide with its own context fields (the top-level `trace_id` is the package's own value).
- Application Insights: set `APPLICATIONINSIGHTS_CONNECTION_STRING` (see `local.settings.json.example`). The Bicep and Terraform in this recipe do **not** provision an Application Insights resource or set that setting.

## Behavior
```mermaid
sequenceDiagram
    participant Client
    participant Function as Azure Function
    participant AI as Application Insights

    Client->>Function: HTTP request with traceparent + x-correlation-id
    Function->>Function: Reuse or create correlation context
    Function->>AI: Emit request telemetry and structured logs
    Function-->>Client: 200 OK with propagated trace headers
    AI-->>Client: Correlated request visible in dashboard views
```

## Run Locally
```bash
cd examples/runtime-and-ops/observability_tracing
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

Then call the endpoint with explicit correlation headers:

```bash
curl -i \
  -H "traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01" \
  -H "x-correlation-id: checkout-req-42" \
  "http://localhost:7071/api/trace-demo"
```

## Expected Output
```text
{"level": "INFO", "logger": "function_app", "message": "Received traced HTTP request.", "invocation_id": "<guid>", "function_name": "trace_demo", "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736", ..., "extra": {"correlation_id": "checkout-req-42", "extra_trace_id": "4bf92f3577b34da6a3ce929d0e0e4736", "extra_span_id": "00f067aa0ba902b7", "generated_traceparent": false, "method": "GET", "path": "/api/trace-demo"}}
{"level": "INFO", "logger": "function_app", "message": "Emitted custom telemetry event.", "invocation_id": "<guid>", ..., "extra": {"telemetry_type": "custom_event", "event_name": "observability_trace_demo", "correlation_id": "checkout-req-42", ...}}
HTTP/1.1 200 OK
x-correlation-id: checkout-req-42
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01
```

!!! note "Log format under the Functions host"
    Application log lines are JSON objects (the recipe passes `functions_formatter=JsonFormatter()` to `setup_logging`); `...` marks fields omitted here. `with_context` adds `invocation_id` and `function_name`, so a line can be matched to the host's `Executing 'Functions.trace_demo'` line for the same invocation, and `extra.correlation_id` carries the request's correlation header.

## Production Considerations
- Sampling: verify Application Insights sampling so traces remain useful during peak load.
- Privacy: avoid logging request bodies or sensitive headers alongside correlation fields.
- Consistency: standardize one correlation header name across callers and downstream services.
- Downstream calls: forward `traceparent`, `tracestate`, and correlation headers when calling other APIs.
- Dashboards: build saved queries around `operation_Id`, and add `correlation_id` and the trace fields (under `extra`; the recipe's `trace_id` and `span_id` extras are stored as `extra_trace_id` and `extra_span_id`).

## Related Links
- [Monitor Azure Functions](https://learn.microsoft.com/en-us/azure/azure-functions/functions-monitoring)
