# Langgraph Tool Use

📖 [Full documentation](https://yeongseon.dev/azure-functions-python/cookbook/patterns/ai-and-agents/langgraph-tool-use/)

Tool-use LangGraph agent with azure-functions-langgraph, routing between a reasoning node and callable tools.

## Run

```bash
pip install -r requirements.txt
cp local.settings.json.example local.settings.json
func start
```

## Endpoints

- `POST /api/agent/tool` — invoke the tool-use agent. JSON body: `{"message": "12 * 3", "thread_id": "optional"}`. The HTTP route runs the compiled graph. Its reasoning node calls the calculator for one complete binary `+`, `-`, or `*` expression and rejects non-finite operands and results. It calls the time tool for the whole word "time" and echoes other input. Response: `{"response": ..., "tool_used": ..., "thread_id": ...}`.
