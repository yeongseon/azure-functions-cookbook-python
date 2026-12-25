# Personal LangGraph Agent

This runnable recipe executes the real `LangGraphApp` route, a compiled model → tool →
model graph, and per-thread checkpoints. The checked-in settings use a deterministic,
state-aware fake model; the graph and adapter are never faked.

## Prerequisites

- Python 3.11+, [uv](https://docs.astral.sh/uv/getting-started/installation/) and
  [Azure Functions Core Tools v4](https://learn.microsoft.com/azure/azure-functions/functions-run-local)
- [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite) only for
  [persistent Blob memory](#persistent-blob-memory)

No Azure account or model key is needed for the default fake model.

## Run

```bash
uv venv
source .venv/bin/activate
uv pip install --python .venv/bin/python -r requirements.txt
cp local.settings.json.example local.settings.json
func start
```

Invoke `POST /api/graphs/personal_agent/invoke`:

```json
{
  "input": {"messages": [{"role": "human", "content": "What is planned for Project Atlas?"}]},
  "config": {"configurable": {"thread_id": "demo-thread"}}
}
```

From a second terminal:

```bash
curl -sS -X POST http://localhost:7071/api/graphs/personal_agent/invoke \
  -H "Content-Type: application/json" \
  -d '{"input":{"messages":[{"role":"human","content":"What is planned for Project Atlas?"}]},"config":{"configurable":{"thread_id":"demo-thread"}}}'
```

The last message in the response contains the sample note about Project Atlas and ends with
`human_turns=1`. Run the same command again and it ends with `human_turns=2`.

Reuse `demo-thread` for a follow-up; another ID has separate state. Thread IDs separate
checkpoints, not authenticated users.

## Verify offline

From the root of a Cookbook checkout, use a separate environment for the
existing SDK-level tests:

```bash
uv venv .venv-personal-agent
uv pip install --python .venv-personal-agent/bin/python \
  -r examples/ai-and-agents/personal_langgraph_agent/requirements.txt \
  "azure-functions-langgraph==0.17.1" "pytest>=9.1,<10"
LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false \
  .venv-personal-agent/bin/python -m pytest -o addopts='' -q \
  tests/test_personal_langgraph_agent.py tests/test_personal_agent_tool_budget.py
```

The tests call the actual registered SDK handler with the fake model and
sample notes tool. A first call returns HTTP 200 and the labelled Atlas result.
A follow-up in the same process and thread reports `human_turns=2`; another
thread starts at `human_turns=1`. The suite also checks the tool-round boundary.

Verified on Python 3.12.16 with the published adapter 0.17.1. This requires
no Functions Host, Azure account, credentials, or model endpoint. It does not
test live indexing, host Function-key enforcement, Azure telemetry, or Blob
persistence. In-memory checkpoints are lost when the worker restarts and
are not shared across workers.

## Customize

- Edit `app/services/notes.py` to replace the labelled, read-only sample data with an
  authorized API. Keep tools harmless and read-only.
- Edit `SYSTEM_PROMPT` in `app/services/graph.py`.
- If the tool name changes, update `PERSONAL_AGENT_FAKE_TOOL_NAME`; startup fails with a
  useful mismatch error rather than hiding stale fake behavior.

## Azure OpenAI

Set `AGENT_MODEL_MODE=azure_openai`, `AZURE_OPENAI_ENDPOINT`, and
`AZURE_OPENAI_DEPLOYMENT`. For local key auth set `AZURE_OPENAI_API_KEY`. For production,
prefer `AZURE_OPENAI_USE_ENTRA_ID=true` and grant the Function identity **Cognitive Services
OpenAI User**. Missing real-mode settings are listed by name before routes are served; the
app never downgrades to fake mode.

## Persistent Blob memory

The default `AGENT_MEMORY_MODE=memory` uses process-local `InMemorySaver`. To preserve the
same graph and tools across restarts, run Azurite and set:

```text
AGENT_MEMORY_MODE=blob
AZURE_STORAGE_CONNECTION_STRING=UseDevelopmentStorage=true
LANGGRAPH_AUTO_CREATE_STORAGE=true
AZFUNC_LANGGRAPH_LOCK_BACKEND=distributed
```

Blob mode uses the adapter's `AzureBlobCheckpointSaver` and
`AzureBlobLeaseThreadLock`. The lock serializes same-thread writes across instances, but it
does not promise exactly-once tool effects. This recipe's tool is read-only. Protect the
storage account, apply retention, and remove test containers after use.

The opt-in lane `hatch run pytest -m e2e tests/e2e/test_personal_agent_azurite.py --no-cov`
starts Azurite itself (the `azurite` executable must be on `PATH`), recreates the
app/checkpointer and proves state survives. It fails, rather than skips, when Azurite cannot
start.

## Safety and operations

The graph permits at most two tool rounds per request and applies model/tool timeouts.
These limits are application-owned and cannot be raised by request configuration. The
adapter's `LoggingRunObserver` emits structured run metadata, not messages, tool
arguments or checkpoint contents. This scope is specific to the observer; application
and exception logs are separate and need their own logging policy. Deployed routes use
Function authentication; keep function keys out of browsers and logs. Azure OpenAI and
Storage incur usage costs; delete test resources when finished.
