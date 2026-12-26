# API Reference

`azure-functions-cookbook-python` is a **content-first cookbook**, not a runtime library. There is no public Python API to import or install as a dependency.

## What this project provides

- **Patterns** — scenario-oriented documents under `docs/patterns/`; production considerations are not production certification.
- **Foundations** — In-depth explanations of cross-cutting topics under `docs/foundations/`.
- **Runnable examples** — self-contained Azure Functions projects under `examples/`, each with its own dependency and verification metadata.

!!! info "This is not a pip package"
    While the repository uses `pyproject.toml` for development tooling (linting, testing, docs), it is **not** intended to be installed as a runtime dependency in your application. You consume it by reading recipes and copying example patterns into your own projects.

## Using the examples

Use [Getting Started](getting-started.md) for entry steps and
[Local Run and Direct Invoke](guides/local-run-and-direct-invoke.md) to choose
between a real Functions host and a direct Python call. Keep configuration in
the example directory, not the repository root; the example's README and
settings template are authoritative.

## Package metadata

The `src/azure_functions_python_cookbook/` directory supports repository metadata
and recipe discovery. It is not a shared application runtime. The generated
`recipes.json` index includes each recipe's declared `verification` level, as
described in [Versions, snapshots, and verification](snapshots-and-verification.md).

Use [Toolkit usage by recipe](toolkit-usage.md) to find which independently published
packages a recipe actually declares, then consult that package's own API docs.

For interactions between those packages, see
[Toolkit composition and decorator order](foundations/toolkit-composition.md).

## Related Documents

- [Getting Started](getting-started.md)
- [Usage](usage.md)
- [Patterns](patterns/index.md)
- [Foundations](foundations/index.md)
