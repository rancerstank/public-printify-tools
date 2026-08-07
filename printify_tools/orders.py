"""Order-related API calls (shop-scoped).

These helpers support common order workflows such as listing orders for a
shop, reading an individual order, creating a new order, and cancelling an
existing one.
"""
from __future__ import annotations

from typing import Any

from .client import PrintifyClient


def list_orders(
    client: PrintifyClient,
    shop_id: str | None = None,
    page: int = 1,
    limit: int = 10,
    status: str | None = None,
) -> dict[str, Any]:
    shop_id = client.require_shop_id(shop_id)
    params: dict[str, Any] = {"page": page, "limit": limit}
    if status:
        params["status"] = status
    return client.get(f"shops/{shop_id}/orders.json", params=params)


def get_order(client: PrintifyClient, order_id: str, shop_id: str | None = None) -> dict[str, Any]:
    shop_id = client.require_shop_id(shop_id)
    return client.get(f"shops/{shop_id}/orders/{order_id}.json")


def create_order(
    client: PrintifyClient, order: dict[str, Any], shop_id: str | None = None
) -> dict[str, Any]:
    shop_id = client.require_shop_id(shop_id)
    return client.post(f"shops/{shop_id}/orders.json", json=order)


def cancel_order(
    client: PrintifyClient, order_id: str, shop_id: str | None = None
) -> dict[str, Any]:
    shop_id = client.require_shop_id(shop_id)
    return client.post(f"shops/{shop_id}/orders/{order_id}/cancel.json")
