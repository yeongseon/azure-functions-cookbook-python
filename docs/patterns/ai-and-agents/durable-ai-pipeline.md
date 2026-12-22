# Durable AI Pipeline

> **Trigger**: HTTP + Durable orchestration | **State**: stateful (workflow) | **Guarantee**: async orchestration | **Difficulty**: advanced | **Showcase**: Durable AI pipeline

## Overview
This recipe uses Durable Functions to orchestrate a multi-step AI workflow on
Azure Functions: embed the request, run vector search, then generate a final
answer from the retrieved context.

The HTTP starter remains a normal cookbook-style route with
`@with_context`, `@openapi`, and `@validate_http`, while the orchestrator and
activities handle the long-running AI workflow. The sample also wires in
`azure-functions-logging-python` so each step can emit structured telemetry.

## When to Use
- You need reliable multi-step AI work that should survive retries and restarts.
- You want to separate embedding, retrieval, and generation into distinct activities.
- You need an HTTP starter endpoint while the actual AI pipeline runs asynchronously.

## When NOT to Use
- You only need a single synchronous chat completion.
- You need token streaming back to the client during generation.
- You do not need orchestration, retries, or durable status endpoints.

## Architecture
```mermaid
flowchart LR
    A[Client] --> B[HTTP starter\nPOST /api/pipeline/start]
    B --> C[@with_context + @openapi + @validate_http]
    C --> D[Durable orchestrator]
    D --> E[Activity: embed query]
    E --> F[Activity: vector search]
    F --> G[Activity: generate answer]
    G --> H[Durable status output]
```

> **Maps to** `examples/ai-and-agents/durable_ai_pipeline/function_app.py`: the starter is `start_pipeline` (route `pipeline/start`), the orchestrator is `pipeline_orchestrator`, and the stages are the `embed_query`, `search_documents`, and `generate_answer` activities. The vector-search/embedding backends are *optional* — the example degrades gracefully when Azure OpenAI / AI Search are not configured.

## Behavior
The sequence below shows the runtime interaction between components.

```mermaid
sequenceDiagram
    participant Client
    participant Starter as HTTP Starter
    participant Orchestrator
    participant Embed
    participant Search
    participant Generate

    Client->>Starter: POST /api/pipeline/start { question }
    Starter->>Orchestrator: start_new("pipeline_orchestrator")
    Orchestrator->>Embed: call_activity("embed_query")
    Embed-->>Orchestrator: vector
    Orchestrator->>Search: call_activity("search_documents")
    Search-->>Orchestrator: matches
    Orchestrator->>Generate: call_activity("generate_answer")
    Generate-->>Orchestrator: final answer
```

> **Maps to** `examples/ai-and-agents/durable_ai_pipeline/function_app.py`: `pipeline_orchestrator` chains `embed_query` → `search_documents` → `generate_answer`; each activity is a no-op fallback when its external service is absent (see the `_openai_client`/`_search_client` guards).

## Prerequisites
- Python 3.11+
- Azure Functions Core Tools v4
- A running Azurite instance for local Durable Functions state
- Azure OpenAI and Azure AI Search resources only if you opt in to real provider calls. The default local sample does not need them.

## Project Structure
```text
examples/ai-and-agents/durable_ai_pipeline/
|- function_app.py
|- host.json
|- local.settings.json.example
|- pyproject.toml
`- README.md
```

## Implementation
The example project is `examples/ai-and-agents/durable_ai_pipeline/`.

`function_app.py` creates a Durable Functions app, configures
`azure-functions-logging-python`, and defines an HTTP starter, an HTTP sample-result
route, an orchestrator, and three Durable activities. The starter route uses the same cookbook decorator stack used by the
HTTP AI recipes:

```python
@app.route(route="pipeline/start", methods=["POST"])
@app.durable_client_input(client_name="client")
@with_context
@openapi(
    summary="Start durable AI pipeline",
    description="Starts a durable workflow that embeds, searches, and generates an answer.",
    tags=["ai"],
)
@validate_http(body=PipelineRequest, response_model=PipelineStartResponse, status_code=202)
async def start_pipeline(
    req: func.HttpRequest, body: PipelineRequest, client: Any, context: func.Context
) -> func.HttpResponse: ...
```

The activities use the `openai` SDK with Azure OpenAI for embedding and answer
generation. The search activity queries Azure AI Search with the generated
vector. That keeps the workflow explicit:

```python
vector = yield context.call_activity("embed_query", payload)
matches = yield context.call_activity(
    "search_documents", {"vector": vector, "top_k": payload.get("top_k", 3)}
)
answer = yield context.call_activity(
    "generate_answer", {"question": payload.get("question", ""), "documents": matches}
)
```

This split makes retries, timeouts, and step-level logging easier to reason
about than a single large handler.

## Run Locally
Start Azurite before starting the Functions host. The copied settings leave the
Azure OpenAI and Azure AI Search endpoints and API keys empty. Keep those
values empty for deterministic fallback activities without paid provider calls.

```bash
cd examples/ai-and-agents/durable_ai_pipeline
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

## Expected Output
```text
Functions:

    start_pipeline: [POST] http://localhost:7071/api/pipeline/start
    sample_result: [GET] http://localhost:7071/api/pipeline/sample-result
    pipeline_orchestrator: durable orchestration trigger
    embed_query: durable activity trigger
    search_documents: durable activity trigger
    generate_answer: durable activity trigger
```

Example request:

```bash
curl -X POST http://localhost:7071/api/pipeline/start \
  -H "Content-Type: application/json" \
  -d '{"question": "How does Azure Functions scale?", "top_k": 3}'
```

Example response:

```json
{
  "instance_id": "pipeline-1234",
  "status_query_get_uri": "http://localhost:7071/runtime/webhooks/durabletask/instances/pipeline-1234"
}
```

## Production Considerations
- Use Durable Functions when the AI pipeline can exceed normal HTTP execution windows.
- Tune retries independently for embedding, retrieval, and generation activities.
- Keep prompts and large search payloads out of orchestration state when possible.
- Use `azure-functions-logging-python` to capture instance IDs, activity latency, and failures.
- Prefer managed identity for Azure OpenAI and Azure AI Search in production.

## Related Links
- [Durable Functions overview](https://learn.microsoft.com/en-us/azure/azure-functions/durable/durable-functions-overview)
- [Azure OpenAI embeddings how-to](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/embeddings)
- [Azure Functions HTTP trigger reference](https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-http-webhook-trigger)
