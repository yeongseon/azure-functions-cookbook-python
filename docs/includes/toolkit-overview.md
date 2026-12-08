The Azure Functions Python DX Toolkit has **eight projects**: seven independently
released tools/libraries and this cookbook. Packages are optional: use a plain
Functions recipe when you only need a trigger or binding. The cookbook owns
runnable recipes, cross-toolkit integration verification, production patterns
and compatibility evidence, **not shared runtime code** or a second API manual.

### Project Roles

Repository names end in `-python`; the linked PyPI distribution names do not.

| Project / source | Distribution | Role in a recipe |
| --- | --- | --- |
| [OpenAPI](https://github.com/yeongseon/azure-functions-openapi-python) | [azure-functions-openapi](https://pypi.org/project/azure-functions-openapi/) | Generate API documents and Swagger UI from route/model metadata; separate from request execution. |
| [Validation](https://github.com/yeongseon/azure-functions-validation-python) | [azure-functions-validation](https://pypi.org/project/azure-functions-validation/) | Validate and serialize HTTP input/output with typed models. |
| [Logging](https://github.com/yeongseon/azure-functions-logging-python) | [azure-functions-logging](https://pypi.org/project/azure-functions-logging/) | Structured logs and invocation/request context. |
| [DB](https://github.com/yeongseon/azure-functions-db-python) | [azure-functions-db](https://pypi.org/project/azure-functions-db/) | SQLAlchemy-backed input/output/client injection; its poll-based pseudo trigger is not native database change tracking. |
| [LangGraph](https://github.com/yeongseon/azure-functions-langgraph-python) | [azure-functions-langgraph](https://pypi.org/project/azure-functions-langgraph/) | Deploy compiled LangGraph graphs through a Functions adapter. The cookbook includes HTTP and Service Bus integration recipes; do not infer every adapter capability from one recipe. |
| [Scaffold](https://github.com/yeongseon/azure-functions-scaffold-python) | [azure-functions-scaffold](https://pypi.org/project/azure-functions-scaffold/) | Generate a starting project; not runtime middleware. |
| [Doctor](https://github.com/yeongseon/azure-functions-doctor-python) | [azure-functions-doctor](https://pypi.org/project/azure-functions-doctor/) | Diagnose project/deployment readiness; not a mandatory request hop. |
| [Cookbook](https://github.com/yeongseon/azure-functions-cookbook-python) | None: [GitHub recipe snapshots](https://github.com/yeongseon/azure-functions-cookbook-python/releases) | Run and adapt recipes; inspect their actual verification limits. |

**Publication check, 2026-12-07:** PyPI reported OpenAPI 0.32.1, validation 0.18.0,
logging 0.16.0, DB 0.9.1, LangGraph 0.17.0, scaffold 0.9.1 and doctor 0.23.1.
GitHub's latest releases matched except logging (v0.17.0) and doctor (v0.23.2).
A GitHub release is not proof of PyPI availability or cookbook compatibility;
use the linked package source for current API guidance and the cookbook's
versioned compatibility evidence for combinations actually exercised.

**Durable Graph is end-of-life**, unsupported and never published to PyPI; it
is not an active toolkit component. Do not confuse it with Azure Durable
Functions or the maintained LangGraph adapter.

### Developer Flow

Choose a runnable recipe, inspect its dependencies and verification level, then
run it locally before adapting it. Scaffold can generate a starting layout;
doctor can check project configuration. Neither replaces recipe tests, a
Functions-host run, or production identity/telemetry decisions. Package-specific
setup and API details belong to the seven upstream projects above.
