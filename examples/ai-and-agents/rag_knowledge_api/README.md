# RAG Knowledge API

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/ai-and-agents/rag-knowledge-api/)

Demonstrates a local RAG API shape with an in-memory retrieval stub and optional Azure AI Search and Azure OpenAI extension points, combined with
`azure-functions-validation-python`, `azure-functions-openapi-python`, and
`azure-functions-logging-python`.

> **Note:** This example uses a **local in-memory fallback stub** for retrieval.
> To wire real services, set the Azure AI Search and Azure OpenAI endpoint/key
> environment variables in `local.settings.json` and replace the stub retriever
> in `function_app.py` with your search client.
>
> `main.bicep` and `main.tf` deploy only the Function App, its plan and storage. They do not
> create Azure OpenAI or Azure AI Search resources (the stub uses neither); create those yourself
> when you replace the stub, since both bill while they exist.

## Endpoints
- `POST /api/ask` — retrieve knowledge chunks and generate a grounded answer
- `POST /api/ingest` — add documents to the knowledge base
- `GET /api/healthz` — lightweight health check

## Run
```bash
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

Ask a question:

```bash
curl -X POST http://localhost:7071/api/ask \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is Azure Functions?",
    "top_k": 3
  }'
```

Ingest documents:

```bash
curl -X POST http://localhost:7071/api/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "documents": [
      {
        "title": "Azure Functions scaling",
        "content": "Azure Functions automatically scales out based on demand.",
        "source": "docs/functions-scaling.md"
      }
    ]
  }'
```

## Notes
- Keep auth level anonymous only for local development.
- Replace local API keys with managed identity or Key Vault in production.
- Tune retrieval settings such as index schema, chunk size, and `top_k` for your corpus.
