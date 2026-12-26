# Configuration

`azure-functions-cookbook-python` is a documentation and example project, not a library. There is no runtime configuration API.

For configuring the tools used in recipe examples, refer to the relevant Azure documentation:

- [Azure Functions host.json reference](https://learn.microsoft.com/en-us/azure/azure-functions/functions-host-json)
- [Azure Functions local.settings.json](https://learn.microsoft.com/en-us/azure/azure-functions/functions-develop-local#local-settings-file)
- [Python v2 programming model](https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-python)

## Local Development Configuration

When running recipes locally, use `local.settings.json` in the **example's
Function App directory**, alongside its `host.json` and `function_app.py`, not
at the cookbook repository root. Start from that example's checked-in settings
template and follow its README for required variables and emulators. Never
commit local secrets. See [Local Run and Direct Invoke](guides/local-run-and-direct-invoke.md)
for the two execution paths and [Development](development.md) for contributor setup.

## Recipe-Specific Configuration

See individual pattern documentation under [Patterns](patterns/index.md) for trigger-specific and binding-specific configuration examples.

## Related Documents

- [Getting Started](getting-started.md)
- [Usage](usage.md)
- [Troubleshooting](troubleshooting.md)
