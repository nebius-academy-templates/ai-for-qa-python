"""Shared fixtures: one isolated sandbox session per test, reset before and after."""

import uuid
from collections.abc import AsyncIterator, Awaitable, Callable

import httpx
import pytest

import testdata
from client import Client


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--api-url", default="http://localhost:8080", help="fake-api base URL")


@pytest.fixture
def api_url(request: pytest.FixtureRequest) -> str:
    return request.config.getoption("--api-url")


@pytest.fixture
async def new_client(api_url: str) -> AsyncIterator[Callable[[], Awaitable[Client]]]:
    """Factory for clients: `alice = await new_client()`. Each client gets its own sandbox session.

    `logged_in=False` skips the login for tests that need no token or log in themselves.
    """
    clients: list[Client] = []

    async def create(logged_in: bool = True) -> Client:
        client = Client(api_url, session_id=f"api-{uuid.uuid4()}")
        clients.append(client)
        try:
            reset = await client.sandbox.reset()
        except httpx.ConnectError as error:
            raise RuntimeError(
                f"fake-api is not reachable at {api_url}. Start it first: ./gradlew :fake-api:run"
            ) from error
        assert reset.status_code == 200, f"Sandbox reset failed: HTTP {reset.status_code}"
        if logged_in:
            await client.auth.log_in(testdata.PHONE, testdata.VALID_OTP)
        return client

    yield create

    for client in clients:
        try:
            reset = await client.sandbox.reset()
            assert reset.status_code == 200, f"Sandbox reset failed: HTTP {reset.status_code}"
        finally:
            await client.__aexit__(None, None, None)
