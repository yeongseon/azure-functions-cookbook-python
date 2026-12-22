# Full Stack CRUD API

> **Trigger**: HTTP | **State**: stateless | **Guarantee**: request-response | **Difficulty**: Advanced | **Showcase**: Full Toolkit

## Overview
This showcase recipe demonstrates a complete REST CRUD API implemented in
`examples/apis-and-ingress/full_stack_crud_api/`.
It combines the Azure Functions Python DX Toolkit packages into one runnable Azure Functions Python v2 app:
`azure-functions-db`, `azure-functions-validation`, `azure-functions-openapi`,
`azure-functions-logging`, plus workflow guidance for `azure-functions-doctor` and
`azure-functions-scaffold`.

The sample exposes a full `items` resource with `GET` list pagination, `GET` by id, `POST`, `PUT`, and
`DELETE`. It is designed as the canonical “everything working together” ingress sample for toolkit users
who want one recipe that shows request contracts, OpenAPI metadata, structured logs, SQLAlchemy models,
and local project setup in one place.

## Integration Matrix
- **db**: `azure-functions-db` manages the shared SQLAlchemy engine lifecycle.
- **validation**: `azure-functions-validation` enforces query and body contracts.
- **openapi**: `azure-functions-openapi` documents the CRUD endpoints.
- **logging**: `azure-functions-logging` formats application log records as JSON; the sample does not correlate them to individual requests.
- **doctor**: `azure-functions-doctor` is the recommended pre-deploy health check.
- **scaffold**: `azure-functions-scaffold` can generate the starting project structure.

## When to Use
- You want one end-to-end sample that demonstrates the full toolkit on a realistic HTTP API.
- You need synchronous CRUD over relational data with a compact SQLAlchemy model.
- You want decorator-based validation and OpenAPI metadata on the same functions.
- You want structured logs and reusable DB wiring without building a large framework layer.

## When NOT to Use
- You need async workflows, long-running jobs, or eventual consistency instead of request-response APIs.
- You need cursor pagination, partial updates, or advanced domain modeling beyond a compact showcase.
- You need repository abstractions, service layering, or multi-table transactions not necessary for a recipe.
- You are building an event-driven ingestion pipeline rather than an HTTP-facing CRUD API.

## Architecture
```mermaid
flowchart LR
    client[Client] --> http[HTTP Trigger]
    http --> validation[Validation]
    validation --> openapi[OpenAPI Metadata]
    openapi --> db[DB Session + SQLAlchemy]
    db --> response[JSON Response]
```

## Behavior
```mermaid
sequenceDiagram
    autonumber
    participant Client
    participant API as Azure Function
    participant Validation
    participant DB as SQLAlchemy + Database

    Client->>API: POST /api/items
    API->>Validation: validate_http(body)
    Validation-->>API: Validated payload
    API->>DB: INSERT item
    DB-->>API: Created row
    API-->>Client: 201 created item

    Client->>API: GET /api/items?page=1&page_size=20
    API->>Validation: validate_http(query)
    Validation-->>API: Validated pagination
    API->>DB: SELECT page + total count
    DB-->>API: Items page
    API-->>Client: 200 paginated list

    Client->>API: PUT /api/items/1
    API->>Validation: validate_http(body)
    Validation-->>API: Validated replacement
    API->>DB: UPDATE item
    DB-->>API: Updated row
    API-->>Client: 200 updated item

    Client->>API: DELETE /api/items/1
    API->>DB: DELETE item
    DB-->>API: Commit
    API-->>Client: 204 no content
```

## Prerequisites
- Python 3.11+
- Azure Functions Core Tools v4
- A SQLAlchemy-compatible database URL in `DB_URL` (SQLite works locally by default)
- Dependencies from `pyproject.toml`, including `azure-functions-db`, `azure-functions-validation`,
  `azure-functions-openapi`, `azure-functions-logging`, `sqlalchemy`, and `pydantic`

## Implementation
The example keeps the app compact while still showing the toolkit integration points clearly.

```python
@app.route(route="items", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
@openapi(
    summary="List items with pagination",
    description=(
        "Returns a paginated item collection using toolkit validation, logging, "
        "and database helpers."
    ),
    tags=["items"],
)
@validate_http(query=PaginationQuery, response_model=ItemListResponse)
def list_items(req: func.HttpRequest, query: PaginationQuery) -> func.HttpResponse: ...
```

Key implementation details:

- **Canonical decorator order**: `@app.route` → `@openapi` → `@validate_http`.
- **db**: `EngineProvider` creates one shared engine and `sessionmaker` provides short-lived sessions.
- **validation**: the list endpoint validates pagination query parameters and the create/update endpoints
  validate JSON bodies before database work starts.
- **openapi**: each CRUD route publishes summary, request-body, and response metadata.
- **logging**: every operation emits structured fields like `operation`, `item_id`, `page`, and `total`.
  Under the Functions host, `setup_logging(format="json")` alone is ignored, so the recipe also passes
  `functions_formatter=JsonFormatter()`; each application log record emitted through the configured host handler is then a JSON object with the fields under `extra` (Functions host lifecycle lines are not affected).
  The recipe does not add a request or invocation identifier (`invocation_id` is `null`) and does not log the
  `X-Request-Id` header, so a log line cannot be tied to one request from these logs alone.
- **SQLAlchemy model**: `models.py` defines the `Item` entity and timestamp fields.
- **doctor**: run `azure-functions-doctor` before shipping to catch missing settings or packaging drift.
- **scaffold**: use `azure-functions-scaffold` to bootstrap a new Function App, then apply this recipe.

## CRUD Surface

| Method | Route | Purpose |
| --- | --- | --- |
| `GET` | `/api/items` | List items with `page` and `page_size` |
| `GET` | `/api/items/{id}` | Fetch one item |
| `POST` | `/api/items` | Create an item |
| `PUT` | `/api/items/{id}` | Replace an existing item |
| `DELETE` | `/api/items/{id}` | Delete an item |

### Responses for missing items and repeated requests

- An unknown integer ID returns `404` with an empty body for GET, PUT with a
  valid body, and DELETE. It is not a problem-details response.
- Only integer IDs match the item route. The
  [local Host run recorded in #595](https://github.com/yeongseon/azure-functions-cookbook-python/issues/595)
  returned `404` for a non-integer ID or an unsupported HTTP method; those
  requests did not reach a CRUD handler.
- Repeating the same valid POST creates a second row with a new ID and returns
  `201` again. The sample does not deduplicate creates or return `409` for them.

### OpenAPI document

With the app running locally, open `http://localhost:7071/api/openapi.json`
or run `curl http://localhost:7071/api/openapi.json`. The recipe serves the
OpenAPI JSON document; it does not register a Swagger UI route.

## Project Structure
```text
examples/apis-and-ingress/full_stack_crud_api/
├── function_app.py
├── host.json
├── local.settings.json.example
├── main.bicep
├── main.tf
├── models.py
├── pyproject.toml
├── README.md
├── recipe.yaml
└── requirements.txt
```

## Configuration
Set these values in `local.settings.json`:

| Setting | Purpose |
| --- | --- |
| `AzureWebJobsStorage` | Azure Functions runtime storage |
| `FUNCTIONS_WORKER_RUNTIME` | Must be `python` |
| `DB_URL` | SQLAlchemy connection string for the shared engine |

Example:

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "UseDevelopmentStorage=true",
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "DB_URL": "sqlite:///./items.db"
  }
}
```

## Run Locally
```bash
cd examples/apis-and-ingress/full_stack_crud_api
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

Importing `function_app.py` never touches the database, so function indexing does not depend on it. For
the default SQLite configuration the `items` table is created on the first request. Run the explicit step
`python function_app.py` (reads `DB_URL`) to initialise the schema up front. For any non-SQLite `DB_URL`
nothing is created implicitly: run that step as a deployment task, or use your own migrations.

## Expected Output
```text
POST /api/items {"name":"Widget","description":"Starter item","price":9.99}
-> 201 {"id":1,"name":"Widget","description":"Starter item","price":9.99,...}

GET /api/items?page=1&page_size=20
-> 200 {
     "page": 1,
     "page_size": 20,
     "total": 1,
     "items": [
       {"id":1,"name":"Widget","description":"Starter item","price":9.99,...}
     ],
     "next_link": null
   }

DELETE /api/items/1
-> 204
```

## Production Considerations
- **Pagination**: offset pagination is simple and good for admin-style APIs, but cursor pagination is more stable for very large tables.
- **Validation bounds**: keep `page_size` capped and body fields bounded to avoid oversized requests.
- **Error handling**: extend the sample with standardized 404/409/problem-details responses if your API contract requires them.
- **Observability**: keep structured logging fields consistent so CRUD operations are easy to trace in Application Insights.
- **Database portability**: the local SQLite setup maps cleanly to Azure SQL or other SQLAlchemy-supported backends.
- **Project hygiene**: run `azure-functions-doctor` during CI or before deployment to detect environment issues early.

## Related Links
- [Azure Functions Python developer guide](https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-python)
- [Azure Functions HTTP trigger](https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-http-webhook-trigger)
- [SQLAlchemy REST Pagination](../data-and-pipelines/sqlalchemy-rest-pagination.md)
