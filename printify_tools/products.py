"""Product-related API calls (shop-scoped).

Publishing endpoints are rate-limited separately (200 requests/30 minutes
as of the current API usage guidelines).
"""
from __future__ import annotations

from typing import Any

from .client import PrintifyClient


def list_products(
    client: PrintifyClient, shop_id: str | None = None, page: int = 1, limit: int = 10
) -> dict[str, Any]:
    shop_id = client.require_shop_id(shop_id)
    return client.get(f"shops/{shop_id}/products.json", params={"page": page, "limit": limit})


def get_product(
    client: PrintifyClient, product_id: str, shop_id: str | None = None
) -> dict[str, Any]:
    shop_id = client.require_shop_id(shop_id)
    return client.get(f"shops/{shop_id}/products/{product_id}.json")


def create_product(
    client: PrintifyClient, product: dict[str, Any], shop_id: str | None = None
) -> dict[str, Any]:
    shop_id = client.require_shop_id(shop_id)
    return client.post(f"shops/{shop_id}/products.json", json=product)


def update_product(
    client: PrintifyClient,
    product_id: str,
    updates: dict[str, Any],
    shop_id: str | None = None,
) -> dict[str, Any]:
    shop_id = client.require_shop_id(shop_id)
    return client.put(f"shops/{shop_id}/products/{product_id}.json", json=updates)


def delete_product(client: PrintifyClient, product_id: str, shop_id: str | None = None) -> None:
    shop_id = client.require_shop_id(shop_id)
    client.delete(f"shops/{shop_id}/products/{product_id}.json")


def publish_product(
    client: PrintifyClient,
    product_id: str,
    shop_id: str | None = None,
    publish_fields: dict[str, Any] | None = None,
) -> None:
    """`publish_fields` defaults to publishing every field Printify supports."""
    shop_id = client.require_shop_id(shop_id)
    fields = publish_fields or {
        "title": True,
        "description": True,
        "images": True,
        "variants": True,
        "tags": True,
        "keyFeatures": True,
        "shipping_template": True,
    }
    client.post(f"shops/{shop_id}/products/{product_id}/publish.json", json=fields)
