# WebSocket Proxy

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/realtime/websocket-proxy/)

Azure Functions front door for Azure Web PubSub that negotiates client tokens and forwards publish requests.

## Prerequisites

- Python 3.11+
- Azure Functions Core Tools v4
- Azure Web PubSub service

## Run Locally

```bash
cd examples/realtime/websocket_proxy
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Authentication

- `negotiate` and `publish` take the caller from `X-MS-CLIENT-PRINCIPAL-ID`, which only App Service authentication (Easy Auth) sets and overwrites. Without it they return `401`; client-sent `x-user-id` is no longer trusted. Put Easy Auth (or an equivalent front door) in front of these routes. `publish` also requires `user_id` to match the caller; any authenticated caller can still publish to any room.
- For local runs only, set `WEBPUBSUB_DEV_USER_ID` in `local.settings.json` (never in Azure).
- `OPTIONS /api/websocket/events` answers only for the host in `WebPubSubConnectionString`; `POST` requires a valid `ce-signature` (HMAC-SHA256 of `ce-connectionid` with the access key), otherwise `401`.

## Expected Output

- `POST /api/websocket/negotiate` returns Web PubSub access metadata.
- `POST /api/websocket/publish` forwards a message to a Web PubSub group.
- `POST /api/websocket/events` handles upstream callbacks from Web PubSub.
