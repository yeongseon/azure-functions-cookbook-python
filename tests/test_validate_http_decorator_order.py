"""Static guard: ``@validate_http`` must never sit above a binding decorator.

When ``@validate_http`` is applied *above* (outer to) an Azure Functions binding
decorator (e.g. ``@app.route``, ``@app.durable_client_input``,
``@app.cosmos_db_output``), the validation decorator receives an SDK
``FunctionBuilder`` instead of the handler. As of azure-functions-validation
0.11.1 this raises a ``RuntimeError`` at import time, but importing every example
under every host configuration is expensive. This AST-only check statically
scans all example source files so a regressed recipe fails fast and clearly,
independent of whether the example is imported during the smoke/e2e suites.

See [how the worker binds handlers, §2](https://yeongseon.dev/azure-functions-python/platform/how-the-worker-binds-handlers/#binding)
-- why decorator order matters.
"""

from __future__ import annotations

import ast

import pytest

from tests._isolation import EXAMPLES_DIR
from tools.recipe_discovery import recipe_files

pytestmark = pytest.mark.repo_infra


def _decorator_leaf_name(dec: ast.expr) -> str | None:
    """Return the final identifier of a decorator, or ``None``.

    Handles bare ``@name``, attribute ``@mod.name`` and call ``@mod.name(...)``.
    """
    node: ast.expr = dec.func if isinstance(dec, ast.Call) else dec
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _db_binding_receivers(tree: ast.AST) -> set[str]:
    """Names bound to a ``DbBindings(...)`` instance (e.g. ``db``).

    ``@db.output`` / ``@db.input`` are azure-functions-db wrappers, not Azure
    Functions SDK binding decorators, so they never produce a ``FunctionBuilder``.
    """
    receivers: set[str] = set()
    for node in ast.walk(tree):
        value: ast.expr | None = None
        targets: list[ast.expr] = []
        if isinstance(node, ast.Assign):
            value, targets = node.value, list(node.targets)
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            value, targets = node.value, [node.target]
        if isinstance(value, ast.Call) and _decorator_leaf_name(value) == "DbBindings":
            receivers.update(t.id for t in targets if isinstance(t, ast.Name))
    return receivers


def _is_binding_decorator(dec: ast.expr, db_receivers: frozenset[str] = frozenset()) -> bool:
    """Return ``True`` for an ``@<obj>.<name>(...)`` Azure Functions binding.

    Binding/trigger decorators are attribute accesses on the FunctionApp (or a
    Blueprint) instance -- ``@app.route``, ``@app.durable_client_input``, etc.
    ``@validate_http`` and ``@with_context`` are bare names, so they are not
    treated as bindings. Attribute decorators on a ``DbBindings`` instance
    (``@db.output``) are SDK-independent wrappers and are excluded.
    """
    node: ast.expr = dec.func if isinstance(dec, ast.Call) else dec
    return (
        isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id not in db_receivers
    )


def _find_dead_handlers(tree: ast.AST) -> list[str]:
    """Return handler names where ``@validate_http`` is above a binding decorator."""
    dead: list[str] = []
    db_receivers = frozenset(_db_binding_receivers(tree))
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        validate_idx: int | None = None
        binding_indices: list[int] = []
        for i, dec in enumerate(node.decorator_list):
            if validate_idx is None and _decorator_leaf_name(dec) == "validate_http":
                validate_idx = i
            if _is_binding_decorator(dec, db_receivers):
                binding_indices.append(i)
        if validate_idx is None or not binding_indices:
            continue
        # index 0 is the topmost/outermost decorator; a binding below
        # @validate_http means @validate_http wrapped a FunctionBuilder.
        if any(validate_idx < binding_idx for binding_idx in binding_indices):
            dead.append(node.name)
    return dead


def _find_db_above_validate(tree: ast.AST) -> list[str]:
    """Return handler names where a ``DbBindings`` decorator is ABOVE ``@validate_http``.

    ``validate_http`` advertises passthrough params as positional-or-keyword but
    accepts only ``req`` positionally; azure-functions-db>=0.9.0 forwards the
    advertised signature positionally, so an outer ``@db.output``/``@db.input``
    raises ``TypeError`` (#503).
    """
    bad: list[str] = []
    db_receivers = _db_binding_receivers(tree)
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        validate_idx: int | None = None
        db_indices: list[int] = []
        for i, dec in enumerate(node.decorator_list):
            if validate_idx is None and _decorator_leaf_name(dec) == "validate_http":
                validate_idx = i
            target = dec.func if isinstance(dec, ast.Call) else dec
            if (
                isinstance(target, ast.Attribute)
                and isinstance(target.value, ast.Name)
                and target.value.id in db_receivers
            ):
                db_indices.append(i)
        if validate_idx is not None and any(i < validate_idx for i in db_indices):
            bad.append(node.name)
    return bad


_APP_FACTORIES = frozenset({"FunctionApp", "DFApp", "Blueprint"})
_BUILDER_SAFE_WRAPPERS = frozenset({"openapi", "validate_http"})


def _app_receivers(tree: ast.AST) -> frozenset[str]:
    """Names bound to a ``FunctionApp``/``DFApp``/``Blueprint`` instance (``app``, ``bp``)."""
    receivers: set[str] = set()
    for node in ast.walk(tree):
        value: ast.expr | None = None
        targets: list[ast.expr] = []
        if isinstance(node, ast.Assign):
            value, targets = node.value, list(node.targets)
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            value, targets = node.value, [node.target]
        if isinstance(value, ast.Call) and _decorator_leaf_name(value) in _APP_FACTORIES:
            receivers.update(t.id for t in targets if isinstance(t, ast.Name))
    return frozenset(receivers)


def _is_app_binding(dec: ast.expr, receivers: frozenset[str]) -> bool:
    node: ast.expr = dec.func if isinstance(dec, ast.Call) else dec
    return (
        isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id in receivers
    )


def _is_builder_safe_wrapper(dec: ast.expr) -> bool:
    """Only the bare (imported) toolkit ``openapi``/``validate_http`` are exempt.

    ``openapi`` registers metadata and returns the original ``FunctionBuilder`` unchanged
    (azure-functions-openapi 0.32.1 ``decorator()`` returns ``original_func``), so a binding
    below it still reaches the worker. A qualified ``@custom.openapi()`` is not that function.
    """
    node: ast.expr = dec.func if isinstance(dec, ast.Call) else dec
    return isinstance(node, ast.Name) and node.id in _BUILDER_SAFE_WRAPPERS


def _find_wrappers_above_binding(tree: ast.AST) -> list[str]:
    """Return handler names where a wrapper decorator sits ABOVE a binding decorator.

    A binding decorator is ``@<receiver>.<name>`` where the receiver is a variable bound to
    a ``FunctionApp``, ``DFApp`` or ``Blueprint`` in the module. Any other decorator (for
    example ``@with_context``, ``@db.output`` or an unknown ``@custom.wrap()``) returns a
    plain wrapper; a binding below it is applied to that wrapper's result, so the SDK
    ``FunctionBuilder`` is discarded and the worker reports
    ``Function <name> does not have a trigger`` (#616, #603, #619). Exempt: bare
    ``@openapi`` (returns the builder unchanged) and bare ``@validate_http`` (above a binding
    it is reported by ``_find_dead_handlers``).
    """
    bad: list[str] = []
    receivers = _app_receivers(tree)
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        decorators = node.decorator_list
        kinds = [_is_app_binding(dec, receivers) for dec in decorators]
        for i, dec in enumerate(decorators):
            if kinds[i] or _is_builder_safe_wrapper(dec):
                continue
            if any(kinds[i + 1 :]):
                bad.append(node.name)
                break
    return bad


def test_no_example_places_a_wrapper_above_a_binding_decorator() -> None:
    offenders: list[str] = []
    for py_file in recipe_files(EXAMPLES_DIR, "*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for handler in _find_wrappers_above_binding(tree):
            rel = py_file.relative_to(EXAMPLES_DIR).as_posix()
            offenders.append(f"{rel}:{handler}")
    assert not offenders, (
        "A wrapper decorator (@with_context, @db.*) is placed ABOVE a binding decorator, so "
        "the function loses its trigger under the Functions worker (#616) in:\n  "
        + "\n  ".join(offenders)
        + "\nPut every binding decorator (@app.route, @app.durable_client_input, "
        "@app.queue_output, ...) above @with_context and the handler."
    )


_HEADER = "app = func.FunctionApp()\n"


@pytest.mark.parametrize(
    "decorators",
    [
        "@with_context\n@openapi(summary='s')",
        "@custom.wrap()",
        "@custom.openapi(summary='s')",
        "@pkg.mod.wrap",
    ],
    ids=["with_context", "attribute-wrapper", "qualified-openapi", "dotted-wrapper"],
)
def test_wrapper_above_binding_is_flagged(decorators: str) -> None:
    tree = ast.parse(
        _HEADER
        + "@app.route(route='x')\n"
        + decorators
        + "\n@app.queue_output(arg_name='q', queue_name='n', connection='c')\ndef h(req, q): ...\n"
    )
    assert _find_wrappers_above_binding(tree) == ["h"]


@pytest.mark.parametrize("factory", ["func.FunctionApp()", "df.DFApp()", "df.Blueprint()"])
def test_binding_first_and_bare_toolkit_wrappers_are_accepted(factory: str) -> None:
    tree = ast.parse(
        f"app = {factory}\n@app.route(route='x')\n@openapi(summary='s')\n"
        "@app.queue_output(arg_name='q', queue_name='n', connection='c')\n"
        "@with_context\n@validate_http(body=B)\ndef h(req, q): ...\n"
    )
    assert _find_wrappers_above_binding(tree) == []


def test_no_example_places_validate_http_above_a_binding_decorator() -> None:
    offenders: list[str] = []
    for py_file in recipe_files(EXAMPLES_DIR, "*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for handler in _find_dead_handlers(tree):
            rel = py_file.relative_to(EXAMPLES_DIR).as_posix()
            offenders.append(f"{rel}:{handler}")
    assert not offenders, (
        "@validate_http is placed ABOVE a binding decorator (inactive validation, "
        "no endpoint metadata) in:\n  " + "\n  ".join(offenders) + "\n"
        "Move @validate_http BELOW the binding decorator (innermost) so it wraps "
        "the handler directly."
    )


def test_no_example_places_db_decorator_above_validate_http() -> None:
    offenders: list[str] = []
    for py_file in recipe_files(EXAMPLES_DIR, "*.py"):
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        for handler in _find_db_above_validate(tree):
            rel = py_file.relative_to(EXAMPLES_DIR).as_posix()
            offenders.append(f"{rel}:{handler}")
    assert not offenders, (
        "A DbBindings decorator (@db.output/@db.input) is placed ABOVE @validate_http "
        "(TypeError on azure-functions-db>=0.9.0, #503) in:\n  "
        + "\n  ".join(offenders)
        + "\nPlace it BELOW @validate_http, directly above the handler."
    )


_DB_SOURCE = """
db = DbBindings()
{decorators}
def h(req, out): ...
"""


def _tree(decorators: str) -> ast.AST:
    return ast.parse(_DB_SOURCE.format(decorators=decorators))


def test_db_output_below_validate_http_is_accepted_and_not_a_binding() -> None:
    tree = _tree("@app.route(route='x')\n@validate_http(body=B)\n@db.output('out', url='u')")
    assert _find_dead_handlers(tree) == []
    assert _find_db_above_validate(tree) == []


def test_db_output_above_validate_http_is_flagged() -> None:
    tree = _tree("@app.route(route='x')\n@db.output('out', url='u')\n@validate_http(body=B)")
    assert _find_db_above_validate(tree) == ["h"]
    assert _find_dead_handlers(tree) == []


def test_annotated_dbbindings_receiver_and_sdk_binding_still_detected() -> None:
    tree = ast.parse(
        "db: Any = DbBindings()\n@validate_http(body=B)\n@app.route(route='x')\ndef h(req): ...\n"
    )
    assert _find_dead_handlers(tree) == ["h"]
    assert _db_binding_receivers(tree) == {"db"}
