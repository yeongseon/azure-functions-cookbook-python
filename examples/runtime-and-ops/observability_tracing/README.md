# Observability Tracing

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/runtime-and-ops/observability-tracing/)

HTTP-triggered tracing recipe showing correlation ID propagation,
structured logging,
and Application Insights-friendly trace context.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)
- Optional: Application Insights connection string for Azure-side telemetry validation

## What It Demonstrates

- Reuse of inbound `traceparent` when an upstream caller already started a trace
- Fallback generation of `traceparent` and `x-correlation-id` when headers are missing; an invalid `x-correlation-id` (non-ASCII, control characters, over 128 characters) is replaced the same way
- Structured logging with `correlation_id`, `trace_id`, `span_id`, and telemetry markers, logging the URL path but never the query string
- Response header propagation so downstream hops can continue the same correlation chain

## Run Locally

```bash
cd examples/runtime-and-ops/observability_tracing
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Expected Output Example

```bash
curl -i \
  -H "traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01" \
  -H "x-correlation-id: checkout-req-42" \
  "http://localhost:7071/api/trace-demo"
```

```text
HTTP/1.1 200 OK
x-correlation-id: checkout-req-42
traceparent: 00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01

{"message": "Tracing metadata attached to logs and response.", "correlation_id": "checkout-req-42", ...}
```

## Notes

- Locally, you mainly validate propagation behavior and structured logs.
- Set `APPLICATIONINSIGHTS_CONNECTION_STRING` (see `local.settings.json.example`) to send telemetry to Application Insights. The Bicep and Terraform here do not provision an Application Insights resource or set that setting.
- Structured fields may not reach the Functions host log, and the standalone JSON mode renames `trace_id`/`span_id` to `extra_trace_id`/`extra_span_id`; see [#592](https://github.com/yeongseon/azure-functions-cookbook-python/issues/592).
- Forward `traceparent`, `tracestate`, and `x-correlation-id` when this function calls downstream APIs.
