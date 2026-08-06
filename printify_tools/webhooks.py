"""Webhook subscription API calls (shop-scoped)."""
from __future__ import annotations

from typing import Any

from .client import PrintifyClient


def list_webhooks(client: PrintifyClient, shop_id: str | None = None) -> list[dict[str, Any]]:
    shop_id = client.require_shop_id(shop_id)
    return client.get(f"shops/{shop_id}/webhooks.json")


def create_webhook(
    client: PrintifyClient, topic: str, url: str, shop_id: str | None = None
) -> dict[str, Any]:
    shop_id = client.require_shop_id(shop_id)
    return client.post(f"shops/{shop_id}/webhooks.json", json={"topic": topic, "url": url})


def delete_webhook(
    client: PrintifyClient, webhook_id: str, shop_id: str | None = None
) -> None:
    shop_id = client.require_shop_id(shop_id)
    client.delete(f"shops/{shop_id}/webhooks/{webhook_id}.json")
