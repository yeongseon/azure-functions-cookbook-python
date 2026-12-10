# Hello HTTP Minimal

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/apis-and-ingress/hello-http-minimal/)

Start here to run your first HTTP-triggered Azure Function: one anonymous
`GET /api/hello` endpoint that returns a greeting. Use another recipe when you
need authentication, background work or persistent state.

## Packages and Verification

- Runtime dependency: the official [`azure-functions`](https://pypi.org/project/azure-functions/)
  SDK (`>=1.21.0` in `pyproject.toml`). No optional toolkit packages are needed.
- `recipe.yaml` declares `verification: func-host`: the required host-smoke
  matrix starts this recipe in a local Functions host. This is not deployed-Azure
  or production-readiness evidence.
- The runnable app registers a Blueprint from `app/functions/http.py`; the
  greeting logic lives in `app/services/hello_service.py`.

## Prerequisites

- Python 3.11–3.14 (use a version supported by your installed Core Tools)
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)
- Git to clone the cookbook; curl or a browser to send the request

No Azure account, cloud credentials or paid resources are required for these steps.

## What It Demonstrates

- The smallest possible `FunctionApp` setup
- A single anonymous `GET` route at `/api/hello`
- Query parameter handling with a default value

## Run Locally

From a new Bash or Zsh terminal (Windows users can use WSL), clone the cookbook:

```bash
git clone https://github.com/yeongseon/azure-functions-cookbook-python.git
cd azure-functions-cookbook-python
cd examples/apis-and-ingress/hello_http_minimal
make install
source .venv/bin/activate
cp -n local.settings.json.example local.settings.json
```

If you already cloned the repository, start from its root and skip the first two
commands. `make install` installs this recipe and its development dependencies,
not the entire cookbook. These commands target Bash/Zsh or WSL, not native
PowerShell. The settings copy preserves an existing file; check that it contains
`FUNCTIONS_WORKER_RUNTIME=python` and
`AzureWebJobsStorage=UseDevelopmentStorage=true`, as in the supplied template.

In a second terminal, start the storage emulator and leave it running:

```bash
azurite
```

Back in the activated recipe environment, start the Functions host:

```bash
func start
```

Wait for the host to list `hello: [GET] http://localhost:7071/api/hello`.
If port 7071 is occupied, stop your other local host or use `func start --port 7072`
and substitute that port in the requests below. Stop the host and Azurite with
Ctrl+C when finished; no cloud cleanup is needed.

## Expected Output Example

```bash
curl -i "http://localhost:7071/api/hello?name=Ada"
```

```text
HTTP/1.1 200 OK
...

Hello, Ada!
```

The headers vary; the status is `200` and the response body is `Hello, Ada!`.
Omit `?name=Ada` to receive `Hello, World!`. You can also open either URL in
your browser. A direct Python handler call does not prove that the host has
discovered the route; use the HTTP request above for that check.

## Limits and Next Steps

This endpoint is deliberately anonymous, including when deployed. Do not send
secrets in the query string or use it for sensitive data. It has no database,
identity integration or delivery guarantee; clients can send repeated requests.

- [Pattern and production considerations](https://yeongseon.dev/azure-functions-python/cookbook/patterns/apis-and-ingress/hello-http-minimal/)
- [Official Python developer guide](https://learn.microsoft.com/azure/azure-functions/functions-reference-python)
- [HTTP auth levels](../http_auth_levels/) for the next security lesson
- [HTTP routing, query and body](../http_routing_query_body/) for a richer API
