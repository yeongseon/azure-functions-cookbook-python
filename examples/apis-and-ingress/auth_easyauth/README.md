# EasyAuth Claims Extraction

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/apis-and-ingress/auth-easyauth-claims/)

EasyAuth principal extraction with role-based access control for Azure Functions.

## Prerequisites

- Python 3.11+
- [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) (local Storage emulator)
- App Service Authentication (EasyAuth) enabled on the Function App

## What It Demonstrates

- Decoding the `X-MS-CLIENT-PRINCIPAL` header (base64-encoded JSON)
- Extracting user claims, identity provider, and user ID from the claims array
- Role-based access control using the `roles` claim
- Returning 401 for unauthenticated requests and 403 for unauthorized requests

## Run Locally

```bash
cd examples/apis-and-ingress/auth_easyauth
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp local.settings.json.example local.settings.json
func start
```

> **Note:** Locally, the `X-MS-CLIENT-PRINCIPAL` header is not injected by
> App Service. You can test by manually passing a base64-encoded principal
> in the header (see Expected Output below).

> **Security:** `X-MS-CLIENT-PRINCIPAL` is only trustworthy when App Service
> Authentication (EasyAuth) sits in front of the function, because EasyAuth
> strips and rewrites that header. If EasyAuth is off, any caller can send a
> forged principal and impersonate any user. `main.bicep` and `main.tf` turn
> EasyAuth on (`authsettingsV2` / `auth_settings_v2`, unauthenticated requests
> get 401) and need `aadClientId` / `aad_client_id` plus the tenant ID. Keep that
> configuration if you adapt the template, and do not expose the app through
> a path that skips EasyAuth.

## Expected Output Example

```bash
# Encode a test principal
PRINCIPAL=$(echo -n '{"auth_typ":"aad","name_typ":"http://schemas.xmlsoap.org/ws/2005/05/identity/claims/name","role_typ":"http://schemas.microsoft.com/ws/2008/06/identity/claims/role","claims":[{"typ":"http://schemas.xmlsoap.org/ws/2005/05/identity/claims/nameidentifier","val":"user-1"},{"typ":"name","val":"Alice"},{"typ":"roles","val":"admin"}]}' | base64)

# Get user claims
curl -s "http://localhost:7071/api/auth/me" \
  -H "X-MS-CLIENT-PRINCIPAL: $PRINCIPAL" | python -m json.tool
```

```json
{
    "identity_provider": "aad",
    "user_id": "user-1",
    "claims": {
        "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/nameidentifier": "user-1",
        "name": "Alice",
        "roles": "admin"
    },
    "roles": ["admin"]
}
```

```bash
# Access admin endpoint
curl -s "http://localhost:7071/api/auth/admin" \
  -H "X-MS-CLIENT-PRINCIPAL: $PRINCIPAL" | python -m json.tool
```

```json
{
    "message": "Welcome, admin!",
    "user_id": "user-1"
}
```
