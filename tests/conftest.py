import socket

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch, tmp_path):
    def local_only(connect):
        def guarded(sock, address):
            # Windows may use loopback sockets to run the async event loop.
            if isinstance(address, tuple) and address[0] in ("127.0.0.1", "::1"):
                return connect(sock, address)
            pytest.fail("External connections are disabled during tests")

        return guarded

    for method in ("connect", "connect_ex"):
        monkeypatch.setattr(socket.socket, method, local_only(getattr(socket.socket, method)))

    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", f"sqlite+aiosqlite:///{tmp_path.as_posix()}/test.db")
    monkeypatch.setenv("TOKEN_SECRET", "test-only-secret")
    monkeypatch.setenv("SARVAM_API_KEY", "")
    monkeypatch.setenv("TOKEN_TTL_SECONDS", "7200")


@pytest.fixture
def client():
    from app.core.config import Settings
    from app.main import create_app

    with TestClient(create_app(Settings(_env_file=None))) as test_client:
        yield test_client
