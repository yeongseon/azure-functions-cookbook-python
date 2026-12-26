# Durable Hello Sequence

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/orchestration-and-workflows/durable-hello-sequence/)

Durable Functions orchestrator chaining activities in sequence.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)

## What It Demonstrates

- HTTP starter endpoint: `POST /api/start-sequence`
- Orchestrator calling `say_hello` for `Tokyo`, `Seattle`, and `London` in order
- Aggregating activity outputs into a final list result

## Run Locally

```bash
cd examples/orchestration-and-workflows/durable_hello_sequence
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
func start
```

## Start Example

```bash
curl -X POST "http://localhost:7071/api/start-sequence"
```

## Expected Output

Recorded with `func start` on a local host. The `POST` returns `202` with an `id` and a `statusQueryGetUri`. Open that URL; when the
orchestration finishes it shows:

```text
"runtimeStatus": "Completed", "output": ["Hello Tokyo!", "Hello Seattle!", "Hello London!"]
```
