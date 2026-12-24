# Queue Producer

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/messaging-and-pubsub/queue-producer/)

HTTP-triggered Azure Function that validates JSON and enqueues tasks to Storage Queue.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)

## What It Demonstrates

- HTTP POST endpoint at `/api/enqueue`
- Queue output binding to `outbound-tasks`
- Payload validation and `202 Accepted` response with generated `message_id`

## Run Locally

```bash
cd examples/messaging-and-pubsub/queue_producer
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
func start
```

## Expected Output

```bash
curl -X POST "http://localhost:7071/api/enqueue" \
  -H "Content-Type: application/json" \
  -d '{"task_type":"email","payload":{"to":"user@example.com"}}'
```

- Response includes `status=accepted` and a generated `message_id`.
- Queue message is written to `outbound-tasks` in Azurite or your configured storage account.

## Limits

A message can hold 48 KiB of JSON (64 KiB after the base64 encoding the output binding applies).
The host indents the JSON before storing it, and that indentation counts. Larger requests get `413`
and nothing is queued. A consumer that reads the queue with the Azure Storage SDK must decode base64.
