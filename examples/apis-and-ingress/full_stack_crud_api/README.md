# Full Stack CRUD API

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/apis-and-ingress/full-stack-crud-api/)

Showcase HTTP API that wires the Azure Functions Python DX Toolkit together around one `items` resource.

## Toolkit Coverage

Each row lists the PyPI distribution you install (what goes in `pyproject.toml`) and the GitHub
repository it comes from. They differ: the repositories carry a `-python` suffix, the packages do not.

| PyPI package | Repository | Role in this example |
| --- | --- | --- |
| `azure-functions-db` | [azure-functions-db-python](https://github.com/yeongseon/azure-functions-db-python) | Shared SQLAlchemy engine and session management |
| `azure-functions-validation` | [azure-functions-validation-python](https://github.com/yeongseon/azure-functions-validation-python) | Query/body validation and response shaping |
| `azure-functions-openapi` | [azure-functions-openapi-python](https://github.com/yeongseon/azure-functions-openapi-python) | Endpoint metadata |
| `azure-functions-logging` | [azure-functions-logging-python](https://github.com/yeongseon/azure-functions-logging-python) | Structured application logs (no request correlation) |

## Files

```text
full_stack_crud_api/
├── function_app.py
├── host.json
├── local.settings.json.example
├── models.py
├── main.bicep
├── main.tf
├── recipe.yaml
├── requirements.txt
├── README.md
└── pyproject.toml
```

## Endpoints

- `GET /api/items?page=1&page_size=20` — list items with pagination (`page` up to 1,000,000, `page_size` up to 100)
- `GET /api/items/{id}` — fetch one item
- `POST /api/items` — create an item (`price` from 0 to 99,999,999.99 with at most two decimal places, matching the `Numeric(10, 2)` column)
- `PUT /api/items/{id}` — replace an item
- `DELETE /api/items/{id}` — delete an item

An unknown integer ID returns an empty `404` on GET, valid PUT, or DELETE.
Submitting the same valid POST twice creates two rows and returns `201` both
times. See the full documentation for Host routing behavior.

To view the OpenAPI document, open `http://localhost:7071/api/openapi.json`
while the app is running. This recipe does not expose a Swagger UI route.

## Run Locally

```bash
cd examples/apis-and-ingress/full_stack_crud_api
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

The sample uses SQLite by default. Importing `function_app.py` never touches the database, so function
indexing does not depend on it. For the default SQLite URL the `items` table is created on the first
request. Initialise it up front with the explicit step (it reads `DB_URL`):

```bash
python function_app.py
```

For any non-SQLite `DB_URL`, nothing is created implicitly: run `python function_app.py` as a deployment
step (or manage the schema with your own migrations) before the app serves traffic.

## Example Requests

```bash
curl -X POST http://localhost:7071/api/items \
  -H "Content-Type: application/json" \
  -d '{"name":"Widget","description":"Starter item","price":9.99}'

curl "http://localhost:7071/api/items?page=1&page_size=20"

curl http://localhost:7071/api/items/1

curl -X PUT http://localhost:7071/api/items/1 \
  -H "Content-Type: application/json" \
  -d '{"name":"Widget Pro","description":"Updated item","price":19.99}'

curl -X DELETE http://localhost:7071/api/items/1 -i
```

## Expected Output

Recorded with `func start` on a local host. On an empty SQLite database, the example requests return `201`, `200`, `200`, `200` and `204`.
The first response looks like this (timestamps differ):

```json
{"id":1,"name":"Widget","description":"Starter item","price":9.99,"created_at":"2026-12-25T14:40:17.716631","updated_at":"2026-12-25T14:40:17.716639"}
```

A later `GET /api/items/1` returns `404` with an empty body.

## Adjacent Toolkit Workflow

- Run `azure-functions-doctor` (`pip install azure-functions-doctor`, then `azure-functions-doctor doctor`) before
  deployment to catch missing settings, packaging issues, and runtime mismatches.
- Use `azure-functions-scaffold` (`pip install azure-functions-scaffold`, then `afs api new`) when you
  want to generate a new Azure Functions project and then apply this CRUD recipe pattern.
