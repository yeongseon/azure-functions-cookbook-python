# Retry and Idempotency

> **Trigger**: Queue Storage | **State**: process-local | **Guarantee**: at-least-once | **Difficulty**: intermediate

## Overview
The `examples/reliability/retry_and_idempotency/` sample combines two resilience patterns in one app:
function-level retry on a timer function and duplicate detection for queue messages in one Python worker process.

Retries can recover from transient failures. Production idempotency must also account for
redeliveries across processes; this sample only demonstrates the process-local case.

## When to Use
- You want to tolerate transient failures without manual replay.
- You process at-least-once queue deliveries and need duplicate safety.
- You need clear examples of retry policy versus business idempotency logic.

## When NOT to Use
- You need distributed deduplication guarantees that cannot rely on in-memory state.
- The trigger is strictly synchronous HTTP and duplicate delivery is not part of the model.
- Permanent validation failures dominate and retries only increase noise.

## Architecture
```mermaid
flowchart LR
    timer[Timer schedule every 5 min] --> retry[scheduled_with_retry]
    producer[Producer] -->|orders queue message| queue[orders queue]
    queue --> consumer[queue_with_idempotency]
    consumer --> decision{duplicate id?}
    decision -->|yes| skip[skip duplicate]
    decision -->|no| process[log first-seen message]
```

## Behavior
```mermaid
sequenceDiagram
    participant Producer
    participant Queue as Queue Storage
    participant Consumer as queue_with_idempotency
    participant Retry as scheduled_with_retry

    Retry->>Retry: timer fires
    Retry->>Retry: fixed-delay retry on transient failure
    Producer->>Queue: enqueue order message
    Queue->>Consumer: deliver message
    Consumer->>Consumer: extract idempotency key
    alt duplicate id
        Consumer-->>Queue: log and skip
    else first-seen id
        Consumer-->>Queue: log first-seen message
    end
```

## Prerequisites
- Python 3.11+
- Azure Functions Core Tools v4
- Azurite for local Storage, or an Azure Storage account configured in `AzureWebJobsStorage`
- An `orders` queue in that storage

## Project Structure
```text
examples/reliability/retry_and_idempotency/
|-- function_app.py
|-- app/functions/retry.py
|-- app/services/idempotency_service.py
|-- host.json
|-- local.settings.json.example
|-- pyproject.toml
`-- README.md
```

## Implementation
In `app/functions/retry.py`, the timer blueprint registers the following retry policy:

```python
@retry_blueprint.retry(strategy="fixed_delay", max_retry_count="3", delay_interval="00:00:05")
```

An uncaught timer execution failure can trigger up to three retries at five-second
intervals (up to four executions including the first). The sample timer only logs
when it fires. A successful run does not demonstrate the retry policy, and this
timer setting does not control how an unsuccessful Queue Storage delivery is retried.

The queue function parses JSON, checks for a nonempty `id`, and calls
`is_duplicate` and `mark_processed` in `app/services/idempotency_service.py`.
It logs a first-seen message and skips an ID already recorded in that worker.
The in-memory `_seen_ids` set is cleared on restart and is not shared by
other Python workers or scaled-out instances. It does not provide durable
deduplication or exactly-once processing.

## Run Locally
Start Azurite and create the `orders` queue before starting the app. The copied
settings use Azurite. To use a Storage account instead, point
`AzureWebJobsStorage` to that account in your local settings and create the queue there.

```bash
cd examples/reliability/retry_and_idempotency
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
func start
```

## Expected Output
Enqueue the same JSON message with a nonempty `id` twice, using the queue trigger’s
configured message encoding. The skip line applies when both deliveries reach the same worker.

```text
[Information] Timer fired. past_due=False. This function retries up to 3 times every 5 seconds.
[Information] Processing idempotent message id=order-123 payload={'id': 'order-123', 'amount': 42}
[Information] Duplicate message detected; skipping id=order-123
[Warning] Missing id field; cannot apply idempotency. payload={'amount': 10}
```

## Production Considerations
- Scaling: persist dedupe records in a shared store such as Redis, Cosmos DB, or SQL.
  Design the dedupe claim and the business side effect together; simply storing an ID
  does not make processing exactly-once.
- Retries: configure retry count and interval based on downstream recovery characteristics.
- Idempotency: choose stable business keys and expiration strategy for dedupe records.
- Observability: tag logs with retry attempt and idempotency key to simplify incident analysis.
- Security: validate payload schema and sanitize logged fields to avoid leaking sensitive data.

## Related Links
- [Queue Consumer](../messaging-and-pubsub/queue-consumer.md)
- [Service Bus Worker](../messaging-and-pubsub/servicebus-worker.md)
- [host.json Tuning](../runtime-and-ops/host-json-tuning.md)
- [Azure Functions error handling and retries](https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-error-pages)
