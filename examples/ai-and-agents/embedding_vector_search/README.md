# Embedding Vector Search

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/ai-and-agents/embedding-vector-search/)

HTTP-triggered sample that creates Azure OpenAI embeddings and uses them to run
a vector query against Azure AI Search.

## Run
```bash
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
func start
```

The Azure OpenAI and Azure AI Search endpoints and keys are empty in the example settings, so
the app returns one offline result. Fill in both services to run a real vector query. An
endpoint without its key (or the reverse), or only one of the two services, returns `503`. A
provider failure returns a generic `502`.

## Endpoint
- `POST /api/search` - return ranked vector matches for a query
