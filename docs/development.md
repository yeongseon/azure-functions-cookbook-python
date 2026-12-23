# Development

This guide covers the day-to-day workflow for improving recipes,
examples, and docs in this repository.

## Local setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) first: the
Makefile uses it to create `.venv` and install Hatch, and Hatch then uses its own
uv installer for the Python 3.11 default environment. An already bootstrapped
checkout needs no uv.

```bash
git clone https://github.com/yeongseon/azure-functions-cookbook-python.git
cd azure-functions-cookbook-python
make install
```

If you do not use Make:

```bash
uv venv --no-python-downloads --python 3.11 .venv
uv pip install --python .venv/bin/python hatch
.venv/bin/hatch env create
```

See [Contributing](contributing.md) and the repository
[CONTRIBUTING.md](https://github.com/yeongseon/azure-functions-cookbook-python/blob/main/CONTRIBUTING.md#local-development-quickstart)
for the native PowerShell path and its WSL 2 caveat.

## Development workflow

1. Pick a recipe-driven change.
2. Update the pattern narrative in `docs/patterns/<category>/`.
3. Update matching runnable example in `examples/<category>/`.
4. Update docs in `docs/` (overview pages and pattern pages).
5. Run checks and docs build.

!!! tip
    Keep recipe text and runnable example behavior synchronized.
    Reviewers should be able to follow docs and reproduce behavior.

## Useful make targets

| Command | Purpose |
| --- | --- |
| `make format` | Format code |
| `make lint` | Ruff + mypy checks |
| `make test` | Run test suite |
| `make security` | Run Bandit security checks |
| `make check-all` | Lint + type + test + security |
| `make doctor` | Read-only check that every tool `make verify` needs is installed (installs and runs nothing) |
| `make check` | Non-mutating lint, format check, mypy, workflow lints and generated-file checks |
| `make integration` | Smoke and e2e suites against emulators the fixtures start (needs `func` and `azurite`; a skipped or empty lane fails) |
| `make verify` | Full local gate: check, tests (skips fail), per-recipe suites, Bicep, worker registration, integration, build, strict docs |
| `make docs` | Build MkDocs site |
| `make docs-serve` | Serve docs locally |

## Repeated recipe files

Recipes are copied and run on their own, so each one keeps its own `Makefile`, `.funcignore`,
`.gitignore` and `app/core/logging.py` instead of importing shared code. To keep those copies from
drifting, the canonical versions live in `scripts/recipe_snippets/`:

```bash
python scripts/gen_recipe_snippets.py          # apply a canonical change to every standard copy
python scripts/gen_recipe_snippets.py --check  # verify (also run by make check and CI)
```

A recipe whose copy must differ is listed in `scripts/gen_recipe_snippets.py` with the reason;
anything else that differs from the canonical copy fails the check.

## Running examples during development

### HTTP API Basic

```bash
cd examples/http_api_basic
pip install -e ".[dev]"
func start
```

### HTTP API with OpenAPI

```bash
cd examples/http_api_openapi
pip install -e ".[dev]"
func start
```

Visit `http://localhost:7071/api/docs` for Swagger UI.

### GitHub Webhook

```bash
cd examples/github_webhook
pip install -e ".[dev]"
func start
```

Set `GITHUB_WEBHOOK_SECRET` before testing signed requests.

### Queue Worker

```bash
cd examples/queue_worker
pip install -e ".[dev]"
func start
```

Use Azurite for local queue execution.

### Timer Job

```bash
cd examples/timer_job
pip install -e ".[dev]"
func start
```

## Quality bar for pull requests

- Clear mapping between recipe and example
- Accurate local run instructions
- Explicit failure handling in code examples
- Production considerations documented
- All checks passing (`make check-all`, `make docs`)

## Documentation-specific workflow

When editing docs:

1. Keep section structure consistent across recipe pages.
2. Use code fences (`bash`, `python`, `json`, `text`) explicitly.
3. Add cross-links to related recipes.
4. Add admonitions for warnings and tips where useful.
5. Confirm links and file paths still match repository layout.

## Before opening a PR

```bash
make check-all
make docs
```

Then verify:

- New recipe pages are linked in `mkdocs.yml`
- Example paths referenced in docs are correct
- No secrets or local-only files are committed

See also: [Testing](testing.md), [Contributing Guidelines](contributing.md)
