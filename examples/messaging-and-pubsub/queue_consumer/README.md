# Queue Consumer

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/messaging-and-pubsub/queue-consumer/)

Queue-triggered Azure Function that parses and processes task messages.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)

## What It Demonstrates

- Queue trigger binding for `outbound-tasks`
- JSON deserialization with graceful invalid payload handling
- Logging message identifiers and `dequeue_count` for retry visibility

## Run Locally

```bash
cd examples/messaging-and-pubsub/queue_consumer
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Create the storage resources

The function does not create these. With Azurite running, and after installing the recipe, run once:

```bash
pip install azure-storage-queue
python -c "from azure.storage.queue import QueueClient; QueueClient.from_connection_string('UseDevelopmentStorage=true', 'outbound-tasks').create_queue()"
```

The host expects base64-encoded queue messages. `send_message` sends plain text by default, which
goes straight to the poison queue, so set the encoding when you send a test message:

```python
from azure.storage.queue import QueueClient, TextBase64EncodePolicy

queue = QueueClient.from_connection_string(
    "UseDevelopmentStorage=true",
    "outbound-tasks",
    message_encode_policy=TextBase64EncodePolicy(),
)
queue.send_message('{"task_type": "report", "payload": {}}')
```

## Run the tests

```bash
python -m pytest tests
```

## Expected Output

- On each queue message, logs show message ID, dequeue count, and task type.
- Invalid JSON messages are logged as errors without crashing the function host.
