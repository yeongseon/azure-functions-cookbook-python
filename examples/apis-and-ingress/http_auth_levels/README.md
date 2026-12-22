# HTTP Auth Levels

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/apis-and-ingress/http-auth-levels/)

HTTP trigger example that demonstrates anonymous, function-key, and admin-key endpoints.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)

## What It Demonstrates

- `AuthLevel.ANONYMOUS` route with no key requirement
- `AuthLevel.FUNCTION` route requiring a function key
- `AuthLevel.ADMIN` route (`/api/only-admin`) requiring the master/admin key

> **Note:** `func start` does not enforce function or master keys. Locally every route
> answers 200 with no key, a wrong key or the real key; a deployed Function App answers 401
> without a valid key. The admin route is `only-admin` because the host reserves routes that
> start with `admin` or `runtime`.

## Run Locally

```bash
cd examples/apis-and-ingress/http_auth_levels
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
func start
```

## Expected Output Example

```bash
curl "http://localhost:7071/api/public"
```

```text
This endpoint is public (anonymous).
```
