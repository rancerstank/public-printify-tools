"""Authenticated HTTP client for the Printify API.

Credentials are read from environment variables so they never live in
this repo -- populate them via the Bitwarden-backed "PowerShell
(secrets)" VS Code terminal profile before running anything here.
"""
from __future__ import annotations

import os
from typing import Any

import requests

from .vault import get_vault_secret

BASE_URL = "https://api.printify.com/v1"
USER_AGENT = "printify-tools/1.0 (+https://github.com/rancerstank/printify-tools)"


class PrintifyAPIError(RuntimeError):
    """Raised when the Printify API returns a non-2xx response."""

    def __init__(self, status_code: int, payload: Any) -> None:
        self.status_code = status_code
        self.payload = payload
        super().__init__(f"Printify API error {status_code}: {payload}")


class PrintifyClient:
    """Thin wrapper around `requests` for the Printify REST API.

    Reads `PRINTIFY_API_TOKEN` and (optionally) `PRINTIFY_SHOP_ID` from
    the environment unless overridden. If `PRINTIFY_API_TOKEN` isn't in
    the environment (e.g. running outside the "PowerShell (secrets)"
    terminal profile), it's fetched directly from Bitwarden Secrets
    Manager via `get_vault_secret`. `shop_id` is required by most
    shop-scoped endpoints (products, orders, uploads, webhooks) -- pass
    it per call or set it once on the client.
    """

    def __init__(self, api_token: str | None = None, shop_id: str | None = None) -> None:
        self.api_token = (
            api_token or os.environ.get("PRINTIFY_API_TOKEN") or get_vault_secret("PRINTIFY_API_TOKEN")
        )
        self.shop_id = shop_id or os.environ.get("PRINTIFY_SHOP_ID")
        self._session = requests.Session()
        self._session.headers.update(
            {
                "Authorization": f"Bearer {self.api_token}",
                "User-Agent": USER_AGENT,
                "Content-Type": "application/json",
            }
        )

    def request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> Any:
        """Call an arbitrary Printify API path, e.g. "catalog/blueprints.json"."""
        response = self._session.request(
            method, f"{BASE_URL}/{path.lstrip('/')}", params=params, json=json
        )
        if not response.ok:
            raise PrintifyAPIError(response.status_code, _safe_json(response))
        if not response.content:
            return None
        return _safe_json(response)

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return self.request("GET", path, params=params)

    def post(self, path: str, json: dict[str, Any] | None = None) -> Any:
        return self.request("POST", path, json=json)

    def put(self, path: str, json: dict[str, Any] | None = None) -> Any:
        return self.request("PUT", path, json=json)

    def delete(self, path: str) -> Any:
        return self.request("DELETE", path)

    def require_shop_id(self, shop_id: str | None = None) -> str:
        shop_id = shop_id or self.shop_id
        if not shop_id:
            raise ValueError(
                "shop_id is required: pass it explicitly or set PRINTIFY_SHOP_ID"
            )
        return shop_id


def _safe_json(response: requests.Response) -> Any:
    try:
        return response.json()
    except ValueError:
        return response.text
