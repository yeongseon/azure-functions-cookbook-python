# Event Hub Consumer

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/streams-and-telemetry/eventhub-consumer/)

Event Hub-triggered Azure Function for near real-time telemetry stream processing.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)
- An Azure Event Hub namespace with a hub named `telemetry`

## Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `EventHubConnection` | Event Hub connection string with EntityPath | `Endpoint=sb://<namespace>.servicebus.windows.net/;SharedAccessKeyName=<name>;SharedAccessKey=<key>;EntityPath=telemetry` |

Set in `local.settings.json` under `Values`. Copy `local.settings.json.example` as a starting template.

## What It Demonstrates

- Event Hub trigger bound to `telemetry`
- Reading event body plus partition key, sequence number, and offset
- Telemetry helper function for stream transformation and logging

## Run Locally

```bash
cd examples/streams-and-telemetry/eventhub_consumer
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
test -f local.settings.json || cp local.settings.json.example local.settings.json
```

Before starting the host, replace the placeholder `Values.EventHubConnection`
in `local.settings.json` with your existing Azure Event Hubs connection string
with Listen access to the `telemetry` hub. If the string contains
`EntityPath`, it must identify that hub. The literal placeholder has no valid
namespace and can prevent the host from starting. Keep the connection string
out of version control. Start Azurite separately for `AzureWebJobsStorage`;
it does not replace the Event Hubs broker.

```bash
func start
```

## Test the transformation offline

From the example directory, after installing `.[dev]`, run:

```bash
python -m pytest -q
```

This tests the telemetry transformation without starting the Functions host,
Azurite, or an Event Hubs listener.

## Expected Output

- Logs include stream metadata (`partition_key`, `sequence_number`, `offset`).
- Telemetry payloads are processed and logged with a normalized status message.
