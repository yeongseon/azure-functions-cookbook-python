# Blueprint Modular App

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/runtime-and-ops/blueprint-modular-app/)

This recipe demonstrates a modular Azure Functions app using `func.Blueprint`.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)

## What it includes

- `function_app.py` registers `health_blueprint` and `users_blueprint`.
- `app/functions/health.py` defines `health_blueprint` and exposes `GET /api/health`.
- `app/functions/users.py` defines `users_blueprint` and exposes:
  - `GET /api/users`
  - `GET /api/users/{id}`
  - `POST /api/users`

The user endpoints use an in-memory dictionary for quick CRUD examples.

## Run locally

```bash
cd examples/runtime-and-ops/blueprint_modular_app
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
func start
```

## Example requests

```bash
curl http://localhost:7071/api/health
curl http://localhost:7071/api/users
curl -X POST http://localhost:7071/api/users -H "Content-Type: application/json" \
  -d '{"id":"u1","name":"Ada"}'
curl http://localhost:7071/api/users/u1
```

## Expected Output

Recorded with `func start` on a local host. In order, the example requests return:

```text
200 {"status": "healthy"}
200 {"users": []}
201 {"id": "u1", "name": "Ada"}
200 {"id": "u1", "name": "Ada"}
```

An unknown ID returns `404` with `{"error": "user not found"}`.
