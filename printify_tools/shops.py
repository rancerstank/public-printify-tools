"""Shop-related API calls.

Use these helpers when you need to inspect the connected Printify shops for an
account or disconnect an existing shop connection.
"""
from __future__ import annotations

from typing import Any

from .client import PrintifyClient


def list_shops(client: PrintifyClient) -> list[dict[str, Any]]:
    return client.get("shops.json")


def disconnect_shop(client: PrintifyClient, shop_id: str | None = None) -> None:
    client.delete(f"shops/{client.require_shop_id(shop_id)}/connection.json")
