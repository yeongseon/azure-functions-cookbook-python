# Durable Human Interaction

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/orchestration-and-workflows/durable-human-interaction/)

Durable Functions workflow waiting for an external approval event with timeout.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)

## What It Demonstrates

- HTTP starter endpoint: `POST /api/start-approval`
- Event endpoint: `POST /api/approve/{instance_id}`
- Orchestrator waiting for `ApprovalEvent` or a 5-minute timer, whichever happens first

## Run Locally

```bash
cd examples/orchestration-and-workflows/durable_human_interaction
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
func start
```

## Start Example

```bash
curl -X POST "http://localhost:7071/api/start-approval"
```

Use the returned `instanceId` to raise approval:

```bash
curl -X POST "http://localhost:7071/api/approve/<instance_id>"
```

## Expected Output

Recorded with `func start` on a local host. The start request returns `202` with an `id` and a `statusQueryGetUri`. The approval request
returns `200`:

```text
ApprovalEvent raised for instance <instance-id>.
```

The status URL then shows `"runtimeStatus": "Completed"` and `"output": "Approved"`. An unknown instance
ID returns `404`; approving a finished instance returns `409`.
