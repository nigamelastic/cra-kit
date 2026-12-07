"""Global test guards: no test may open a network connection."""

from __future__ import annotations

import socket
from collections.abc import Iterator

import pytest

from cra_kit.constants import DISCLAIMER

__all__ = ["DISCLAIMER"]


@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Fail immediately if any test tries to use the network."""

    def blocked(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("Network access is disabled in cra-kit tests")

    monkeypatch.setattr(socket.socket, "connect", blocked)
    monkeypatch.setattr(socket.socket, "connect_ex", blocked)
    monkeypatch.setattr(socket, "create_connection", blocked)
    monkeypatch.setattr(socket, "getaddrinfo", blocked)
    yield
