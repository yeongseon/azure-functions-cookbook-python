# DB Input and Output Bindings

> **Trigger**: HTTP | **State**: stateless | **Guarantee**: at-most-once | **Difficulty**: intermediate

## Overview
This recipe demonstrates declarative database read and write operations using
`azure-functions-db-python` input and output bindings.
The input binding injects query results directly into your handler.
The output binding accepts data via a `DbOut` helper — call `.set()` to write rows.

Both patterns avoid manual driver setup.
You declare the connection URL, table, and query in decorators,
and `azure-functions-db-python` handles engine creation, execution, and cleanup.

## When to Use
- You need CRUD endpoints backed by PostgreSQL, MySQL, or SQL Server.
- You want declarative data access without raw SQLAlchemy sessions in handlers.
- You want a FastAPI-like decorator experience on Azure Functions.

## When NOT to Use
- You need multi-step transactions spanning several handlers or external systems.
- You require low-level ORM session control, custom connection lifecycle management, or vendor-specific driver features.
- You want event-driven ingestion rather than request-response database access.

## Architecture
```mermaid
flowchart TD
    A[Client] -->|GET /api/items| B[list_items\n@db.input(query)]
    B --> C[(Database)]
    C --> D[JSON response body]
    A -->|POST /api/items| E[create_item\n@db.output(table)]
    E --> C
    E --> F[201 Created]
```

## Prerequisites
- Python 3.11+
- Azure Functions Core Tools v4
- SQLite needs no extra driver. For a server database, install the matching optional driver, such as `azure-functions-db[postgres]`.
- A running database with an `items` table
- `DB_URL` app setting with a SQLAlchemy connection string

## Project Structure
```text
my-db-api/
|- function_app.py
|- host.json
|- local.settings.json.example
|- pyproject.toml
`- README.md
```

## Implementation
Initialize `DbBindings` once and apply decorators to each handler.

**Read — list items with a SQL query:**

```python
import json

import azure.functions as func
from azure_functions_db import DbBindings

app = func.FunctionApp()
db = DbBindings()


@app.route(route="items", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
@db.input(
    "items",
    url="%DB_URL%",
    query="SELECT * FROM items WHERE active = :active",
    params={"active": True},
)
def list_items(req: func.HttpRequest, items: list[dict]) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps(items, default=str),
        mimetype="application/json",
    )
```

`@db.input` injects the query result as `items: list[dict]`.
The `%DB_URL%` syntax resolves from app settings at runtime.

**Read — single item by primary key:**

```python
@app.route(route="items/{id}", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
@db.input("item", url="%DB_URL%", table="items", pk=lambda req: {"id": req.route_params["id"]})
def get_item(req: func.HttpRequest, item: dict | None) -> func.HttpResponse:
    if item is None:
        return func.HttpResponse("Not found", status_code=404)
    return func.HttpResponse(json.dumps(item, default=str), mimetype="application/json")
```

**Write — insert a new item:**

```python
from azure_functions_db import DbOut


@app.route(route="items", methods=["POST"], auth_level=func.AuthLevel.ANONYMOUS)
@db.output("out", url="%DB_URL%", table="items")
def create_item(req: func.HttpRequest, out: DbOut) -> func.HttpResponse:
    body = req.get_json()
    out.set({"name": body["name"], "price": body["price"], "active": True})
    return func.HttpResponse("Created", status_code=201)
```

`@db.output` injects a `DbOut` instance. Call `out.set()` with a dict (single row)
or `list[dict]` (batch insert). The handler return value is independent of the write.

When you combine `@db.output` with `@validate_http` and `@with_context` (as the
runnable recipe does), keep this order, outermost first:

```python
@app.route(route="items", methods=["POST"])
@openapi(summary="Create item", tags=["items"])
@with_context
@validate_http(body=ItemCreate, response_model=ItemResponse, status_code=201)
@db.output("out", url="%DB_URL%", table="items")
def create_item(
    req: func.HttpRequest, body: ItemCreate, out: DbOut, context: func.Context
) -> func.HttpResponse: ...
```

!!! warning "Keep `@db.output` below `@validate_http`"
    With `azure-functions-db` 0.9.0, placing `@db.output` **above** `@validate_http`
    raises `TypeError: ... takes from 0 to 1 positional arguments but 3 were given`
    when the Python worker invokes the handler. `@validate_http` exposes `out` as a
    positional-or-keyword parameter but accepts only `req` positionally, and
    0.9.0 forwards the exposed signature positionally. 0.9.1 accepts either order.
    The order above works on every release this recipe allows, so keep it.

## Behavior
```mermaid
sequenceDiagram
    participant Client
    participant List as list_items
    participant Create as create_item
    participant Bindings as DbBindings
    participant DB as Database

    Client->>List: GET /api/items
    List->>Bindings: Resolve @db.input query
    Bindings->>DB: SELECT active items
    DB-->>List: Query results
    List-->>Client: 200 JSON array
    Client->>Create: POST /api/items
    Create->>Bindings: out.set(row)
    Bindings->>DB: INSERT row
    Create-->>Client: 201 Created
```

## Run Locally

Follow the [recipe setup instructions](https://github.com/yeongseon/azure-functions-cookbook-python/blob/main/examples/data-and-pipelines/db_input_output/README.md#run) to select the driver and prepare the database before starting the host.

Set `DB_URL` in `local.settings.json`:

```json
{
  "Values": {
    "AzureWebJobsStorage": "UseDevelopmentStorage=true",
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "DB_URL": "postgresql+psycopg://user:pass@localhost:5432/mydb"
  }
}
```

## Expected Output
```text
GET /api/items
-> 200 [{"id": 1, "name": "Widget", "price": 9.99, "active": true}]

GET /api/items/1
-> 200 {"id": 1, "name": "Widget", "price": 9.99, "active": true}

POST /api/items {"name": "Gadget", "price": 19.99}
-> 201 Created
```

## Production Considerations
- Scaling: each function instance creates its own connection pool; monitor pool exhaustion under high concurrency.
- Retries: clients should retry on transient 5xx errors; writes should be idempotent (use upsert with `action="upsert"` and `conflict_columns`).
- Idempotency: accept client-supplied IDs or use natural keys to prevent duplicate inserts on retry.
- Observability: log request correlation IDs alongside query parameters and row counts.
- Connection pooling: `azure-functions-db-python` creates engines lazily; use `EngineProvider` when sharing connections across bindings.

## Scaffold Starter
```bash
afs api new my-db-api
cd my-db-api
pip install -e .[dev]
func start
```

`afs api new` pre-wires OpenAPI, validation, and doctor. The scaffold CLI has no database
feature flag, so add `azure-functions-db` to the generated `pyproject.toml` yourself and wire
`EngineProvider` as shown above.

## Related Links
- [Azure SQL bindings for Azure Functions](https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-azure-sql)
