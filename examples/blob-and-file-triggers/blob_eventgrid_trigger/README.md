# Blob Event Grid Trigger

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/blob-and-file-triggers/blob-eventgrid-trigger/)

Blob-triggered Azure Function configured for Event Grid source notifications.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)

## What It Demonstrates

- Blob trigger with `source="EventGrid"`
- Faster event-driven invocation compared with polling-based blob scanning
- Logging blob details for low-latency upload workflows

## Run Locally

```bash
cd examples/blob-and-file-triggers/blob_eventgrid_trigger
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Run the tests

```bash
python -m pytest tests
```

## Trigger it locally

This trigger uses `source=EventGrid`, so it does not poll: uploading a file to Azurite alone does
not run the function. With Azurite and the host running, upload a blob:

```bash
pip install azure-storage-blob
python -c "from azure.storage.blob import BlobServiceClient; c = BlobServiceClient.from_connection_string('UseDevelopmentStorage=true').get_container_client('events'); c.exists() or c.create_container(); c.upload_blob('hello.txt', b'hello', overwrite=True)"
```

Then deliver the event the way Event Grid would. The extension needs `url`, `eTag` and `blobType`;
use a new `eTag` value to replay the same blob:

```bash
curl -X POST "http://localhost:7071/runtime/webhooks/blobs?functionName=Host.Functions.process_blob_eventgrid" \
  -H "Content-Type: application/json" \
  -H "aeg-event-type: Notification" \
  -d '[{"id":"1","topic":"local","subject":"/blobServices/default/containers/events/blobs/hello.txt","eventType":"Microsoft.Storage.BlobCreated","eventTime":"2026-01-01T00:00:00Z","data":{"url":"http://127.0.0.1:10000/devstoreaccount1/events/hello.txt","eTag":"local-1","blobType":"BlockBlob"},"dataVersion":"1","metadataVersion":"1"}]'
```

The host answers `202 Accepted` and then runs the function.

## Expected Output

- Blob events for `events/{name}` invoke the function quickly after upload.
- Logs include blob name and size with an Event Grid-specific trigger path.
