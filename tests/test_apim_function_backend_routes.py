"""The APIM backend's literal health route must win over ``catalog/{item_id}``.

The Functions host resolves overlapping routes in function-name order, so the
literal-route function has to sort before the parameterised one.
"""

from __future__ import annotations

from tests._isolation import load_example_module


def test_health_route_function_sorts_before_the_item_route_function() -> None:
    module = load_example_module("apis-and-ingress/apim_function_backend")
    names_by_route = {
        getattr(function.get_trigger(), "route"): function.get_function_name()
        for function in module.app.get_functions()
    }

    assert names_by_route["catalog/health"] < names_by_route["catalog/{item_id}"]
