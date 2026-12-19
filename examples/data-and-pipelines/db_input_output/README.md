# DB Input and Output Bindings

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/data-and-pipelines/db-input-output/)

Demonstrates `azure-functions-db-python` input/output bindings with SQLAlchemy-backed storage,
combined with `azure-functions-validation-python` and `azure-functions-openapi-python`.

## Run

```bash
pip install -e ".[dev]"
cp local.settings.sample.json local.settings.json
func start
```

## Endpoints

- `GET /api/items` — list all items
- `POST /api/items` — create an item (JSON body: `{"name": "...", "category": "...", "price": 9.99}`)

## Inspect the OpenAPI contract

From this recipe directory, after installing its dependencies:

```bash
python - <<'PYTHON'
from azure_functions_openapi import get_openapi_json
from function_app import app

print(get_openapi_json(title="Cookbook recipe", version="1.0.0", app=app))
PYTHON
```

No Functions host or OpenAPI HTTP route is needed. The `GET /api/items` response `200` is an array of `ItemResponse` objects.
