# DB Input and Output Bindings

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/data-and-pipelines/db-input-output/)

Demonstrates `azure-functions-db-python` input/output bindings with SQLAlchemy-backed storage,
combined with `azure-functions-validation-python` and `azure-functions-openapi-python`.

## Run

```bash
pip install -e ".[dev]"
cp local.settings.sample.json local.settings.json
python -c "import sqlite3; from pathlib import Path; sqlite3.connect('local.db').executescript(Path('schema.sql').read_text(encoding='utf-8'))"
func start
```

The sample uses SQLite and creates the table from [schema.sql](schema.sql). Run the initialization from this recipe directory, which is also where the SQLite URL resolves. For PostgreSQL, run `pip install "azure-functions-db[postgres]>=0.8.1"` in the same environment, set `DB_URL=postgresql+psycopg://...`, and apply the same table DDL in that database with your SQL client before starting the host. The bindings do not create the table.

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
