"""The e2e Azurite fixture must not silently reuse an Azurite it did not start.

Uses real loopback sockets on ephemeral ports; no Core Tools or Azurite is needed.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import closing, contextmanager
import socket

import pytest

from tests.e2e import conftest as host

pytestmark = pytest.mark.repo_infra


@contextmanager
def _listener() -> Iterator[int]:
    with closing(socket.socket()) as server:
        server.bind(("127.0.0.1", 0))
        server.listen()
        yield int(server.getsockname()[1])


def _free_port() -> int:
    with _listener() as port:
        pass
    return port


def test_busy_port_fails_at_once_with_a_clear_message() -> None:
    with _listener() as busy, pytest.raises(pytest.fail.Exception, match=f"{busy} already in use"):
        host._fail_if_port_in_use((_free_port(), busy))


def test_free_ports_pass() -> None:
    host._fail_if_port_in_use((_free_port(), _free_port()))
