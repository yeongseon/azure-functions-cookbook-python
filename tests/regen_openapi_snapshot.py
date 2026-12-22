"""Regenerate the committed OpenAPI convergence snapshot.

Run intentionally when a spec change is expected::

    hatch run python -m tests.regen_openapi_snapshot

See tests/test_openapi_endpoint_convergence.py and
yeongseon/azure-functions-python-cookbook#119.
"""

from __future__ import annotations

import json

from tests.test_openapi_endpoint_convergence import SNAPSHOT_PATH, _generate_spec


def main() -> None:
    spec = _generate_spec()
    SNAPSHOT_PATH.write_text(
        json.dumps(spec, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {SNAPSHOT_PATH}")


if __name__ == "__main__":
    main()
