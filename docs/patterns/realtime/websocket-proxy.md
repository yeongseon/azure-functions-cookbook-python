# WebSocket Proxy

> **Trigger**: HTTP + Web PubSub | **Guarantee**: at-most-once | **Complexity**: intermediate

## Overview
The `examples/realtime/websocket_proxy/` recipe shows how Azure Functions can act as a thin control plane in front of Azure Web PubSub. Functions issue client access tokens, accept publish requests from trusted callers, and handle upstream callbacks from the Web PubSub service.

This pattern works well when you want managed WebSocket infrastructure but still want application logic, authorization, and observability to stay inside Functions. It is especially useful for collaborative dashboards, live device updates, or browser sessions that need simple serverless fan-out.

## When to Use
- You need managed WebSocket connectivity without running your own socket gateway.
- Functions should control token issuance and message forwarding.
- Upstream events from Web PubSub need to be processed by serverless handlers.

## When NOT to Use
- You need durable ordered delivery like a queue or log broker.
- Clients must replay missed updates after reconnect.
- A plain HTTP polling model is sufficient.

## Architecture
```mermaid
flowchart LR
    client[WebSocket client] --> negotiate[POST /api/websocket/negotiate]
    negotiate --> wps[Azure Web PubSub]
    publisher[Trusted publisher] --> publish[POST /api/websocket/publish]
    publish --> wps
    wps --> callbacks[POST /api/websocket/events]
    callbacks --> logs[Structured logs]
```

## Behavior
```mermaid
sequenceDiagram
    participant Client
    participant Function as Functions API
    participant WPS as Azure Web PubSub

    Client->>Function: POST /websocket/negotiate
    Function-->>Client: access URL + token
    Client->>WPS: connect via WebSocket
    Function->>WPS: send_to_group(message)
    WPS->>Function: upstream callback
    Function-->>WPS: handled=True
```

## Implementation
The negotiate endpoint creates a Web PubSub access token through the SDK, and the publish endpoint forwards a room message after HTTP validation.

```python
@app.route(route="websocket/publish", methods=["POST"])
@with_context
@openapi(
    summary="Publish Web PubSub message",
    tags=["Realtime"],
    route="/api/websocket/publish",
    method="post",
)
@validate_http(body=PublishRequest)
def publish(req: func.HttpRequest, body: PublishRequest) -> func.HttpResponse:
    client = _build_webpubsub_client()
    client.send_to_group(group=body.room, message=body.message, content_type="text/plain")
```

The callback endpoint handles upstream events from Web PubSub and logs CloudEvent-style metadata with `azure-functions-logging`.

## Run Locally
1. `cd examples/realtime/websocket_proxy`
2. Create and activate a virtual environment.
3. `pip install -e ".[dev]"`
4. Copy `local.settings.json.example` to `local.settings.json`.
5. Set `WebPubSubConnectionString` and `WEBPUBSUB_HUB_NAME`.
6. Set `WEBPUBSUB_DEV_USER_ID` to a test user (local only; in Azure the identity comes from App Service authentication).
7. Run `func start` and test negotiate, publish, and callback routes.

## Expected Output
```text
[Information] Issued Web PubSub access token user_id=local-user
[Information] Forwarded WebSocket message through Web PubSub room=ops user_id=ada message=service degraded
[Information] Received Web PubSub upstream callback event_type=azure.webpubsub.sys.connected
```

!!! note "Log format under the Functions host"
    Application log lines are JSON objects (the recipe passes `functions_formatter=JsonFormatter()` to `setup_logging`), and the `extra=` fields shown above appear inside the `extra` object. `with_context` adds `invocation_id` and `function_name`, so a line can be matched to the host's `Executing 'Functions.<name>'` line for the same invocation.

## Production Considerations
- Token scope: issue least-privilege roles and short expirations.
- Trust boundary: `negotiate` and `publish` take the caller from `X-MS-CLIENT-PRINCIPAL-ID`, which only App Service authentication (Easy Auth) sets and overwrites; they return `401` without it, so put authentication in front of them. `publish` also requires `user_id` to match the caller. Any authenticated caller can still publish to any room, so add room authorization for real use.
- Callback validation: `OPTIONS` answers only for the configured Web PubSub host, and `POST` requires a valid `ce-signature` (HMAC-SHA256 of `ce-connectionid` with the access key).
- Fan-out cost: understand service limits and concurrent connection pricing.
- History: persist important events elsewhere if reconnect replay matters.

## Related Links
- [Azure Web PubSub overview](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/overview)
- [Use Azure Functions with Azure Web PubSub](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/reference-server-sdk-python)
- [Build realtime apps with Azure Web PubSub Service](https://learn.microsoft.com/en-us/azure/azure-web-pubsub/concept-service-internals)
