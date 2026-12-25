# Durable Retry Pattern

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/orchestration-and-workflows/durable-retry-pattern/)

Durable Functions orchestration retrying a flaky activity.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)

## What It Demonstrates

- HTTP starter endpoint: `POST /api/start-retry`
- Orchestrator using `RetryOptions` with 5-second interval and 3 attempts
- Activity that intermittently fails to simulate transient errors

## Run Locally

```bash
cd examples/orchestration-and-workflows/durable_retry_pattern
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
func start
```

## Start Example

```bash
curl -X POST "http://localhost:7071/api/start-retry"
```

## Expected Output

Recorded with `func start` on a local host. The `POST` returns `202` with a `statusQueryGetUri`. The activity fails at random
(60% of attempts), so the finished orchestration is usually `"runtimeStatus": "Completed"` with
`Succeeded with payload: demo`, but about one run in five uses all three attempts and ends as
`"Failed"` with `RuntimeError: Transient activity failure. Please retry.` That is the demonstration,
not a setup problem.
