"""Async client for fake-api: one player-like object with a section per endpoint group.

Every request carries the per-test X-Sandbox-Session header and is attached
to Allure with its response. Sections return ApiResponse and never assert:
assertions belong to the tests.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import allure
import httpx


@dataclass(frozen=True)
class ApiResponse:
    status_code: int
    json: Any
    elapsed_ms: int

    @property
    def body(self) -> Any:
        assert 200 <= self.status_code < 300, f"HTTP {self.status_code} has no success body: {self.json}"
        return self.json

    @property
    def error(self) -> Any:
        assert not 200 <= self.status_code < 300, f"HTTP {self.status_code} is a success, not an error: {self.json}"
        return self.json


class Client:
    """One sandbox session against fake-api; open it with `async with`."""

    def __init__(self, base_url: str, session_id: str) -> None:
        self.base_url = base_url
        self.session_id = session_id
        self.token: str | None = None
        self._http = httpx.AsyncClient(
            base_url=base_url,
            headers={"X-Sandbox-Session": session_id},
            timeout=httpx.Timeout(25.0),
        )
        self.auth = AuthApi(self)
        self.orders = OrdersApi(self)
        self.region = RegionApi(self)
        self.rides = RidesApi(self)
        self.sandbox = SandboxApi(self)

    async def __aenter__(self) -> Client:
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self._http.aclose()

    async def request(
        self,
        method: str,
        path: str,
        *,
        json_body: Any = None,
        params: dict[str, str] | None = None,
        authorized: bool = True,
    ) -> ApiResponse:
        headers = {"Authorization": f"Bearer {self.token}"} if authorized and self.token else {}
        response = await self._http.request(method, path, json=json_body, params=params, headers=headers)
        result = ApiResponse(
            status_code=response.status_code,
            json=response.json() if response.content else None,
            elapsed_ms=int(response.elapsed.total_seconds() * 1000),
        )
        _attach(method, response, json_body)
        return result


def _attach(method: str, response: httpx.Response, json_body: Any) -> None:
    request = response.request
    request_text = f"{method} {request.url}\n" + "\n".join(f"{k}: {v}" for k, v in request.headers.items())
    if json_body is not None:
        request_text += "\n\n" + json.dumps(json_body, indent=2)
    response_text = f"HTTP {response.status_code} in {int(response.elapsed.total_seconds() * 1000)} ms\n\n{response.text}"
    allure.attach(request_text, name=f"Request {method} {request.url.path}", attachment_type=allure.attachment_type.TEXT)
    allure.attach(response_text, name=f"Response {response.status_code}", attachment_type=allure.attachment_type.TEXT)


class AuthApi:
    """Endpoints under /auth."""

    def __init__(self, client: Client) -> None:
        self._client = client

    async def request_otp(self, phone: str) -> ApiResponse:
        return await self._client.request("POST", "/auth/phone", json_body={"phone": phone}, authorized=False)

    async def verify_otp(self, phone: str, code: str) -> ApiResponse:
        return await self._client.request(
            "POST", "/auth/otp", json_body={"phone": phone, "code": code}, authorized=False
        )

    async def log_in(self, phone: str, code: str) -> str:
        """Full happy-path login; stores the bearer token on the client for the data endpoints."""
        self._client.token = (await self.verify_otp(phone, code)).body["token"]
        return self._client.token


class OrdersApi:
    """Endpoints under /orders."""

    def __init__(self, client: Client) -> None:
        self._client = client

    async def list(self) -> ApiResponse:
        return await self._client.request("GET", "/orders")


class RegionApi:
    """Endpoints under /region."""

    def __init__(self, client: Client) -> None:
        self._client = client

    async def status(self) -> ApiResponse:
        return await self._client.request("GET", "/region/status", authorized=False)


class RidesApi:
    """Endpoints under /rides."""

    def __init__(self, client: Client) -> None:
        self._client = client

    async def options(self, from_: str, to: str) -> ApiResponse:
        return await self._client.request("GET", "/rides/options", params={"from": from_, "to": to})

    async def create(self, from_: str, to: str, ride_option_id: int) -> ApiResponse:
        return await self._client.request(
            "POST", "/rides", json_body={"from": from_, "to": to, "rideOptionId": ride_option_id}
        )

    async def complete(self, ride_id: int) -> ApiResponse:
        return await self._client.request("POST", f"/rides/{ride_id}/complete")

    async def cancel(self, ride_id: int) -> ApiResponse:
        return await self._client.request("POST", f"/rides/{ride_id}/cancel")


class SandboxApi:
    """Sandbox control plane. A 200 only means the flag flipped: verify the effect on data endpoints."""

    def __init__(self, client: Client) -> None:
        self._client = client

    async def set_state(self, condition: str, enabled: bool) -> ApiResponse:
        return await self._client.request(
            "POST", "/sandbox/state", json_body={"condition": condition, "enabled": enabled}, authorized=False
        )

    async def reset(self) -> ApiResponse:
        return await self._client.request("POST", "/sandbox/reset", authorized=False)

    async def snapshot(self) -> ApiResponse:
        return await self._client.request("GET", "/sandbox/state", authorized=False)
