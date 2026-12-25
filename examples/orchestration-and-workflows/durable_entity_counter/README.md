# Durable Entity Counter

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/orchestration-and-workflows/durable-entity-counter/)

Durable Entity example managing counter state.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)

## What It Demonstrates

- Entity trigger with `add`, `reset`, and `get` operations
- HTTP signal endpoint: `POST /api/counter/{operation}`
- HTTP read endpoint: `GET /api/counter`

## Run Locally

```bash
cd examples/orchestration-and-workflows/durable_entity_counter
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
func start
```

## Use Example

```bash
curl -X POST "http://localhost:7071/api/counter/add?value=3"
curl -X GET "http://localhost:7071/api/counter"
curl -X POST "http://localhost:7071/api/counter/reset"
```

## Expected Output

Recorded with `func start` on a local host. The signal requests return `200` with a text confirmation. Signals are asynchronous, so a read
sent immediately afterwards can still show the old value.

```text
Signaled 'add' operation for durable entity 'counter_entity'.
{"value": 3}
Signaled 'reset' operation for durable entity 'counter_entity'.
```

Reading again after the reset returns `{"value": 0}`.
