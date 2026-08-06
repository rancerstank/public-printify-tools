"""Catalog (blueprints, print providers, variants) API calls.

Catalog endpoints are rate-limited separately from the rest of the API
(100 requests/minute per account as of the current API usage guidelines).
"""
from __future__ import annotations

from typing import Any

from .client import PrintifyClient


def list_blueprints(client: PrintifyClient) -> list[dict[str, Any]]:
    return client.get("catalog/blueprints.json")


def get_blueprint(client: PrintifyClient, blueprint_id: int) -> dict[str, Any]:
    return client.get(f"catalog/blueprints/{blueprint_id}.json")


def list_print_providers(client: PrintifyClient, blueprint_id: int) -> list[dict[str, Any]]:
    return client.get(f"catalog/blueprints/{blueprint_id}/print_providers.json")


def list_variants(
    client: PrintifyClient, blueprint_id: int, print_provider_id: int
) -> dict[str, Any]:
    return client.get(
        f"catalog/blueprints/{blueprint_id}/print_providers/{print_provider_id}/variants.json"
    )
