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

    for name in ("connect", "connect_ex", "sendto", "sendmsg", "sendall", "send"):
        monkeypatch.setattr(socket.socket, name, blocked, raising=False)
    for name in (
        "create_connection",
        "getaddrinfo",
        "gethostbyname",
        "gethostbyname_ex",
        "gethostbyaddr",
        "getnameinfo",
        "getfqdn",
    ):
        monkeypatch.setattr(socket, name, blocked, raising=False)
    yield
