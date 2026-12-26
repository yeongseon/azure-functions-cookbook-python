"""Scaffold a new flat cookbook recipe.

Usage:
    python scripts/new_recipe.py --category apis-and-ingress --name my_recipe

Creates ``examples/<category>/<name>/`` with the flat recipe file set (function_app.py,
README.md, recipe.yaml, host.json, local.settings.json.example, pyproject.toml, tests/).
The starter depends only on ``azure-functions`` and ships one passing test.
``--with-dx-libraries`` opts into the logging and OpenAPI integrations.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import sys

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EXAMPLES_DIR = REPO_ROOT / "examples"
_VALID_DIFFICULTY = ("Beginner", "Intermediate", "Advanced")
_REQUIREMENTS_SCRIPT = Path(__file__).with_name("gen_requirements.py")
_REQUIREMENTS_SPEC = importlib.util.spec_from_file_location(
    "gen_requirements", _REQUIREMENTS_SCRIPT
)
assert _REQUIREMENTS_SPEC is not None and _REQUIREMENTS_SPEC.loader is not None
gen_requirements = importlib.util.module_from_spec(_REQUIREMENTS_SPEC)
_REQUIREMENTS_SPEC.loader.exec_module(gen_requirements)


def _title_from_name(name: str) -> str:
    return " ".join(word.capitalize() for word in name.split("_"))


def _function_app_py(title: str, *, dx_libraries: bool) -> str:
    if not dx_libraries:
        return '''from __future__ import annotations

import azure.functions as func

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


@app.route(route="ping")
def ping(req: func.HttpRequest) -> func.HttpResponse:
    """Return a simple OK response."""
    return func.HttpResponse("ok", status_code=200)
'''
    return f'''from __future__ import annotations

import azure.functions as func
from azure_functions_logging import JsonFormatter, get_logger, setup_logging
from azure_functions_openapi import openapi

setup_logging(format="json", functions_formatter=JsonFormatter())
logger = get_logger(__name__)
app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


@app.route(route="ping")
@openapi(summary="{title} ping", description="Health probe for the {title} recipe.")
def ping(req: func.HttpRequest) -> func.HttpResponse:
    """Return a simple OK response."""
    logger.info("{title} ping received")
    return func.HttpResponse("ok", status_code=200)
'''


_TEST_PY = """from __future__ import annotations

import azure.functions as func

from function_app import app


def test_ping_returns_ok() -> None:
    request = func.HttpRequest(method="GET", url="http://localhost/api/ping", body=b"")

    (function,) = app.get_functions()
    response = function.get_user_function()(request)

    assert response.status_code == 200
    assert response.get_body() == b"ok"
"""


def _readme_md(title: str, description: str) -> str:
    return f"""# {title}

{description}

## Run

```bash
pip install -e ".[dev]"
cp local.settings.json.example local.settings.json
pytest
func start
```

## Endpoints

- `GET /api/ping` — health probe
"""


def _recipe_yaml(slug: str, title: str, category: str, description: str, difficulty: str) -> str:
    # yaml.safe_dump (not manual string interpolation) so a normal
    # description containing ": " or other YAML-significant characters is
    # quoted correctly instead of corrupting the document.
    data = {
        "slug": slug,
        "title": title,
        "category": category,
        "description": description,
        "difficulty": difficulty,
        "verification": "docs",
    }
    return yaml.safe_dump(data, sort_keys=False)


_HOST_JSON = {
    "version": "2.0",
    "extensionBundle": {
        "id": "Microsoft.Azure.Functions.ExtensionBundle",
        "version": "[4.*, 5.0.0)",
    },
}

_LOCAL_SETTINGS = {
    "IsEncrypted": False,
    "Values": {
        "AzureWebJobsStorage": "UseDevelopmentStorage=true",
        "FUNCTIONS_WORKER_RUNTIME": "python",
    },
}


def _pyproject_toml(name: str, title: str, *, dx_libraries: bool) -> str:
    extra = (
        '  "azure-functions-logging>=0.15.0",\n  "azure-functions-openapi>=0.30.0",\n'
        if dx_libraries
        else ""
    )
    return f"""[build-system]
requires = ["hatchling>=1.27.0"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
include = ["function_app.py"]

[project]
name = "{name}"
version = "0.1.0"
description = "{title} example for Azure Functions."
requires-python = ">=3.11"
dependencies = [
  "azure-functions>=1.21.3",
{extra}]

[project.optional-dependencies]
dev = [
  "pytest>=8.3.5",
  "ruff>=0.11.0",
]

[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]
"""


def create_recipe(
    category: str,
    name: str,
    *,
    description: str | None = None,
    difficulty: str,
    dx_libraries: bool = False,
    examples_dir: Path = DEFAULT_EXAMPLES_DIR,
) -> Path:
    """Create a new flat recipe directory and return its path.

    Raises ``ValueError`` if the category does not exist, the name is not a
    valid snake_case identifier, the target already exists, or difficulty
    is not one of the values the README-table generator accepts. The scaffold
    depends only on ``azure-functions``; ``dx_libraries=True`` explicitly adds the
    logging and OpenAPI companion libraries and their wiring.
    """
    if not name.replace("_", "").isalnum() or not name.islower() or name[0].isdigit():
        raise ValueError(f"name must be lowercase snake_case: {name!r}")

    if difficulty not in _VALID_DIFFICULTY:
        raise ValueError(f"difficulty must be one of {_VALID_DIFFICULTY}: {difficulty!r}")

    category_dir = examples_dir / category
    if not category_dir.is_dir():
        available = sorted(
            p.name for p in examples_dir.iterdir() if p.is_dir() and not p.name.startswith("_")
        )
        raise ValueError(f"unknown category {category!r}; choose one of: {', '.join(available)}")

    target = category_dir / name
    if target.exists():
        raise ValueError(f"recipe already exists: {target}")

    slug = name.replace("_", "-")
    title = _title_from_name(name)
    desc = description or f"{title} recipe for Azure Functions Python v2."

    target.mkdir(parents=True)
    (target / "function_app.py").write_text(_function_app_py(title, dx_libraries=dx_libraries))
    (target / "README.md").write_text(_readme_md(title, desc))
    (target / "recipe.yaml").write_text(_recipe_yaml(slug, title, category, desc, difficulty))
    (target / "host.json").write_text(json.dumps(_HOST_JSON, indent=2) + "\n")
    (target / "local.settings.json.example").write_text(
        json.dumps(_LOCAL_SETTINGS, indent=2) + "\n"
    )
    (target / "tests").mkdir()
    (target / "tests" / "test_function_app.py").write_text(_TEST_PY)
    (target / "pyproject.toml").write_text(_pyproject_toml(name, title, dx_libraries=dx_libraries))
    (target / "requirements.txt").write_text(gen_requirements.render(target / "pyproject.toml"))
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scaffold a new flat cookbook recipe.")
    parser.add_argument("--category", required=True, help="Existing examples/ category directory")
    parser.add_argument("--name", required=True, help="Recipe directory name (snake_case)")
    parser.add_argument("--description", default=None, help="One-line recipe description")
    parser.add_argument(
        "--difficulty",
        required=True,
        choices=_VALID_DIFFICULTY,
        help="Recipe difficulty shown in the README table",
    )
    parser.add_argument(
        "--with-dx-libraries",
        action="store_true",
        help="Also depend on and wire azure-functions-logging and azure-functions-openapi",
    )
    args = parser.parse_args(argv)

    try:
        target = create_recipe(
            args.category,
            args.name,
            description=args.description,
            difficulty=args.difficulty,
            dx_libraries=args.with_dx_libraries,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    rel = target.relative_to(REPO_ROOT)
    print(f"Created recipe: {rel}")
    print("Next steps:")
    print(f"  1. Implement the trigger logic in {rel}/function_app.py")
    print(f"  2. Refine the description in {rel}/README.md and {rel}/recipe.yaml")
    print(
        f"  3. Write a docs page at docs/patterns/{args.category}/<slug>.md and add "
        "docs_url to recipe.yaml once it exists"
    )
    print("  4. Sync requirements: python scripts/gen_requirements.py")
    print("  5. Run: hatch run pytest tests/test_recipes.py tests/test_example_discovery.py -q")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
