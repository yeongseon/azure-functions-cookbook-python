# LangGraph Agent

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/ai-and-agents/langgraph-agent/)

Demonstrates `azure-functions-langgraph-python` adapter with `azure-functions-logging-python`,
`azure-functions-validation-python`, and `azure-functions-openapi-python`.

## Run

```bash
pip install -r requirements.txt
cp local.settings.sample.json local.settings.json
func start
```

## Endpoints

- `POST /api/agent/invoke` — invoke the LangGraph agent (JSON body: `{"message": "...", "thread_id": "..."}`)

The HTTP route runs the compiled graph for each request. The optional `thread_id` is
returned with the response; this stateless example does not retain conversation history.
