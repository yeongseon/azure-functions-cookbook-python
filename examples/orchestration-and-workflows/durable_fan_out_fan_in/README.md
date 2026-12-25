# Durable Fan-Out Fan-In

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/orchestration-and-workflows/durable-fan-out-fan-in/)

Durable Functions fan-out/fan-in orchestration with parallel activities.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)

## What It Demonstrates

- HTTP starter endpoint: `POST /api/start-fanout`
- Orchestrator scheduling five activity tasks in parallel
- Waiting for all parallel tasks via `context.task_all(tasks)`

## Run Locally

```bash
cd examples/orchestration-and-workflows/durable_fan_out_fan_in
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
func start
```

## Start Example

```bash
curl -X POST "http://localhost:7071/api/start-fanout"
```

## Expected Output

Recorded with `func start` on a local host. The `POST` returns `202` with an `id` and a `statusQueryGetUri`. Open that URL; when the
orchestration finishes it shows:

```text
"runtimeStatus": "Completed", "output": ["Processed item-1", "Processed item-2", "Processed item-3", "Processed item-4", "Processed item-5"]
```
