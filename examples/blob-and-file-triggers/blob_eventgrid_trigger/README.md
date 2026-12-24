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

## Expected Output

- Blob events for `events/{name}` invoke the function quickly after upload.
- Logs include blob name and size with an Event Grid-specific trigger path.
