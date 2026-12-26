# Retry and Idempotency

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/reliability/retry-and-idempotency/)

This recipe pairs timer retries with a demonstration of process-local queue deduplication.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)
- An `orders` queue in the storage used by `AzureWebJobsStorage`

## Retry behavior

- `scheduled_with_retry` has a function-level retry policy:
  - strategy: fixed delay
  - max retries: 3
  - delay: 5 seconds
An uncaught timer execution failure can trigger up to three retries at five-second
intervals (up to four executions including the first). The sample timer only logs
when it fires; a successful run does not demonstrate a retry. This policy is not
the Queue Storage trigger’s dequeue policy.

## Idempotency behavior

- `queue_with_idempotency` reads messages from the `orders` queue
- expects payload like `{"id":"order-123","amount":42}`
- skips IDs already recorded in the current Python worker process

The set is in memory only. A worker restart clears it, and separate workers or
scaled-out instances do not share it. The sample only logs the work and does not
provide durable deduplication or guarantee exactly-once processing.

## Run locally

Start Azurite and create the `orders` queue before starting the app. The copied
settings point to Azurite; if using a Storage account instead, set
`AzureWebJobsStorage` to that account in your local settings and create the queue
there.

```bash
cd examples/reliability/retry_and_idempotency
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
func start
```

To see a skip, enqueue the same JSON message with a nonempty `id` twice,
using the queue trigger’s configured message encoding.
