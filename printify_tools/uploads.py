"""Image upload API calls.

Printify exposes a lightweight upload endpoint that accepts either a remote URL
or base64-encoded bytes. These helpers wrap that endpoint so image files can be
uploaded before they are attached to a product payload.
"""
from __future__ import annotations

from typing import Any

from .client import PrintifyClient


def list_uploads(client: PrintifyClient, page: int = 1, limit: int = 10) -> dict[str, Any]:
    return client.get("uploads.json", params={"page": page, "limit": limit})


def get_upload(client: PrintifyClient, upload_id: str) -> dict[str, Any]:
    return client.get(f"uploads/{upload_id}.json")


def upload_image_by_url(client: PrintifyClient, file_name: str, url: str) -> dict[str, Any]:
    return client.post("uploads/images.json", json={"file_name": file_name, "url": url})


def upload_image_by_base64(
    client: PrintifyClient, file_name: str, contents_b64: str
) -> dict[str, Any]:
    return client.post(
        "uploads/images.json", json={"file_name": file_name, "contents": contents_b64}
    )
