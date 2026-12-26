# Installation

This project is a documentation-first cookbook for Azure Functions Python v2.
You do not install it as a package to use an API. Instead, you clone the
repository, read a recipe, and run one of the matching example projects.

!!! info "Cookbook vs library"
    `azure-functions-cookbook-python` is not a runtime dependency.
    It is a recipe collection with runnable reference apps under `examples/`.

## Prerequisites

- Python `3.11` through `3.14` (the project currently targets `>=3.11,<3.15`)
- Azure Functions Core Tools v4 (`func` command)
- Git
- Optional: Azurite for local queue testing
- Optional: GNU Make for standardized development/test commands

Check the [Python and hosting compatibility matrix](stability-and-compatibility.md#python-and-hosting-compatibility)
before choosing a deployment version. The Cookbook's install range and Azure
Functions plan support are separate.

## Clone the Repository

```bash
git clone https://github.com/yeongseon/azure-functions-cookbook-python.git
cd azure-functions-cookbook-python
```

## Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

```bash
# macOS / Linux
source .venv/bin/activate
```

## Install Development Dependencies

You can use either the Makefile workflow or direct `pip` commands.

### Option A: Makefile workflow (recommended)

```bash
make install
```

This bootstraps Hatch and installs the project environments used for
linting, testing, security checks, and docs.

### Option B: pip workflow

```bash
pip install -e ".[dev,docs]"
```

## Verify Tooling

```bash
func --version
python --version
```

If you plan to run queue recipes locally, start Azurite in another terminal:

```bash
azurite --queuePort 10001
```

## Windows PowerShell

Use [WSL 2](https://learn.microsoft.com/windows/wsl/install) for the POSIX
Makefile and full contributor checks. The steps below are a native PowerShell
path for the minimal HTTP recipe; they are not a native Windows verification
result. In particular, the Cookbook's [recorded Host checks](compatibility.md)
do not establish Windows x64 or ARM64 coverage.

Install Git, Python 3.12, [Core Tools v4 for Windows](https://learn.microsoft.com/azure/azure-functions/functions-run-local#install-the-azure-functions-core-tools),
and [Azurite](https://learn.microsoft.com/azure/storage/common/storage-use-azurite).
Open a new terminal after installing the tools, then check what will be used:

```powershell
python --version
func --version
azurite --version
```

If `python` does not report 3.12, select your 3.12 installation (for example,
`py -3.12` if the Python launcher is installed) for the venv command below.
From the root of your clone, enter the recipe before creating its own venv:

```powershell
Set-Location .\examples\apis-and-ingress\hello_http_minimal
python -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip install -e .
if (-not (Test-Path .\local.settings.json)) {
    Copy-Item .\local.settings.json.example .\local.settings.json
}
```

Leave any existing settings file intact. For a local-only run, confirm its
`Values` set `FUNCTIONS_WORKER_RUNTIME` to `python` and `AzureWebJobsStorage`
to `UseDevelopmentStorage=true`. Do not use a production connection string.
For recipe development dependencies, use `-e ".[dev]"` instead of `-e .`.
With [uv](https://docs.astral.sh/uv/getting-started/installation/) already installed,
the equivalent base install is
`uv pip install --python .\.venv\Scripts\python.exe -e .`.

Start `azurite` at its default ports in a second terminal. In the recipe
terminal, activate the venv and start Core Tools:

```powershell
.\.venv\Scripts\Activate.ps1
func start
```

If PowerShell blocks the activation script on a managed computer, leave the
computer's policy in place. The explicit `python.exe` commands above do not
need activation; use the [WSL 2 recipe path](patterns/apis-and-ingress/hello-http-minimal.md)
for the end-to-end run.

After Core Tools lists `hello`, send the request from another PowerShell
terminal. Use `Invoke-WebRequest` instead of the `curl` alias:

```powershell
$response = Invoke-WebRequest -UseBasicParsing -Uri 'http://localhost:7071/api/hello?name=Ada'
$response.StatusCode
$response.Content
```

Expect `200` and `Hello, Ada!`. Stop both Core Tools and Azurite with Ctrl+C.
Storage-backed recipes, such as the [queue consumer](patterns/messaging-and-pubsub/queue-consumer.md),
need their own recipe directory, environment, and settings; do not reuse the
HTTP recipe's venv or settings file. Errors finding tools or loading the host
are covered in [Troubleshooting](troubleshooting.md#azure-functions-host-issues).

## Project Structure Overview

```text
azure-functions-cookbook-python/
  docs/
    foundations/         Core concepts (execution model, triggers & bindings)
    patterns/           Pattern deep-dives organized by category
    reference/          Reference pages
    guides/             Practical guides
  examples/             Runnable Azure Functions sample apps
    apis-and-ingress/   HTTP trigger examples
    messaging-and-pubsub/  Queue and Service Bus examples
    orchestration-and-workflows/  Durable Functions examples
    ...                 13 category directories
  src/                  Internal package metadata and tooling support
  tests/                Repository test suite
  mkdocs.yml            Documentation site navigation and config
  Makefile              Standardized developer commands
```

## Run a First Example

```bash
cd examples/apis-and-ingress/hello_http_minimal
pip install -e .
func start
```

Then call:

```bash
curl http://localhost:7071/api/hello
```

## What to Read Next

- Start with [Getting Started](getting-started.md)
- Browse patterns in [Patterns Overview](patterns/index.md)
- Understand the architecture in [Foundations](foundations/index.md)

!!! tip "New contributors"
    If you want to improve cookbook content, continue with
    [Development](development.md), [Testing](testing.md), and
    [Contributing Guidelines](contributing.md).
