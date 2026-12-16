# Queue Scheduled Dispatch

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/scheduled-and-background/queue-scheduled-dispatch/)

Timer-driven scheduled dispatch pattern that releases due work onto Azure Storage Queue for downstream workers.

## Prerequisites

- Python 3.11+
- Azure Functions Core Tools v4
- Azurite or an Azure Storage account with queue support

## Run Locally

```bash
cd examples/scheduled-and-background/queue_scheduled_dispatch
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Expected Output

- Every 5 minutes the timer evaluates scheduled items.
- Due items are written to the `scheduled-dispatch` queue for at-least-once downstream processing.
- Every due item is enqueued again on every tick (nothing records what was sent), so workers must be idempotent.
- Each entry needs a UTC offset in `scheduled_for`; invalid entries are logged and skipped without blocking the valid ones.
- Several due items in one run become one queue message each.
