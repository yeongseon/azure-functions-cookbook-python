from __future__ import annotations

import warnings

import pytest

from tests._isolation import EXAMPLES_DIR, load_example_module

RECIPES = sorted(
    path.parent.relative_to(EXAMPLES_DIR).as_posix()
    for path in EXAMPLES_DIR.glob("*/*/function_app.py")
)


@pytest.mark.parametrize("recipe", RECIPES)
def test_recipe_json_logging_is_not_ignored_under_the_functions_host(
    recipe: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Given: the Functions environment, where setup_logging(format="json") alone is ignored
    monkeypatch.setenv("FUNCTIONS_WORKER_RUNTIME", "python")

    # When: the recipe is imported and calls setup_logging
    with warnings.catch_warnings():
        warnings.filterwarnings("error", message=".*'format' parameter is ignored")
        load_example_module(recipe)

    # Then: no "format is ignored" warning was raised
