# Event Grid Event Router

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/messaging-and-pubsub/eventgrid-event-router/)

Event Grid-triggered Azure Function that routes events to different handlers using event type and subject filters.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite), started before `func start`. The host keeps the Event Grid webhook's system key in `AzureWebJobsStorage`, so it does not start without it
- An Event Grid publisher or sample payloads posted to the local Event Grid webhook

## What It Demonstrates

- `@app.event_grid_trigger(...)` in the Python v2 programming model
- Structured logging with `azure-functions-logging-python` and local fallbacks
- Route selection for `Microsoft.Storage.BlobCreated` and custom `Contoso.Items.ItemArchived` events
- Fallback handling for unmatched events

## Run Locally

```bash
cd examples/messaging-and-pubsub/eventgrid_router
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

Send a sample blob-created event:

```bash
curl -X POST "http://localhost:7071/runtime/webhooks/EventGrid?functionName=route_events" \
  -H "aeg-event-type: Notification" \
  -H "Content-Type: application/json" \
  -d '[{"id":"1","topic":"demo","subject":"/blobServices/default/containers/inbound-blobs/blobs/report.csv","eventType":"Microsoft.Storage.BlobCreated","eventTime":"2026-01-01T00:00:00Z","data":{"url":"https://example.blob.core.windows.net/inbound-blobs/report.csv","api":"PutBlob"},"dataVersion":"1.0","metadataVersion":"1"}]'
```

## Supported Event Schema

Only the Event Grid event schema is supported. Configure the subscription with that
schema; a CloudEvents delivery fails.

## Check the subscription handshake

Event Grid validates a webhook endpoint before it delivers events. To see the same exchange locally:

```bash
curl -X POST "http://localhost:7071/runtime/webhooks/EventGrid?functionName=route_events" \
  -H "Content-Type: application/json" \
  -H "aeg-event-type: SubscriptionValidation" \
  -d '[{"id":"1","topic":"local","subject":"","eventType":"Microsoft.EventGrid.SubscriptionValidationEvent","eventTime":"2026-01-01T00:00:00Z","data":{"validationCode":"local-code"},"dataVersion":"1","metadataVersion":"1"}]'
```

The host answers `{"validationResponse":"local-code"}` without running the function.

## Expected Output

- Blob-created events are logged with `route_key=blob_created` and blob details.
- Premium custom archive events are logged with `route_key=premium_item_archived`.
- Unknown events fall through to the warning-based fallback handler.
