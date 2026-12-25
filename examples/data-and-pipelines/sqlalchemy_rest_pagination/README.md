# SQLAlchemy REST Pagination

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/data-and-pipelines/sqlalchemy-rest-pagination/)

HTTP API example that combines:

- `azure-functions-db-python` for shared engine management
- SQLAlchemy ORM for the `Item` model and paginated queries
- `azure-functions-validation-python` for request/query validation
- `azure-functions-openapi-python` for API documentation metadata
- `azure-functions-logging-python` for structured logs

## Files

```text
sqlalchemy_rest_pagination/
|-- function_app.py
|-- host.json
|-- local.settings.json.example
|-- models.py
|-- README.md
`-- pyproject.toml
```

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

The sample uses SQLite by default and creates the `items` table on startup; SQLite needs no extra driver. For PostgreSQL, install `pip install "azure-functions-db[postgres]>=0.8.1"` in the same environment and set `DB_URL` to a `postgresql+psycopg://...` URL. Create the target database first. The application creates the table at startup if the configured role has DDL permission; it does not migrate existing tables.

## Endpoints

- `GET /api/items?page=1&page_size=20` — list items with offset pagination
- `POST /api/items` — create an item

## Example Requests

```bash
curl -X POST http://localhost:7071/api/items \
  -H "Content-Type: application/json" \
  -d '{"name":"Widget","price":9.99}'

curl "http://localhost:7071/api/items?page=1&page_size=20"
```

## Expected Output

Recorded with `func start` on a local host. On an empty SQLite database, `POST` returns `201` and the list returns `200`
(timestamps differ):

```json
{"page":1,"page_size":20,"total":1,"items":[{"id":1,"name":"Widget","price":9.99,"created_at":"2026-12-25T14:40:27.140035"}],"next_link":null}
```

## Inspect the OpenAPI contract

From this recipe directory, after installing its dependencies:

```bash
python - <<'PYTHON'
from azure_functions_openapi import get_openapi_json
from function_app import app

print(get_openapi_json(title="Cookbook recipe", version="1.0.0", app=app))
PYTHON
```

No Functions host or OpenAPI HTTP route is needed. The `GET /api/items` response `200` uses `PaginatedItemsResponse`.
