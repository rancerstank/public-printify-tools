"""Copy every product from one Printify shop into another, keeping the
destination in sync on repeated runs.

The source shop is untouched -- this creates/updates products in the
destination shop, it does not move or delete anything. New products are
created as drafts (not published to any sales channel); publishing is a
separate step via `printify_tools.publish_product` if you want that too.

If a product with the same title already exists in the destination, its
variants/print areas/description/tags are compared against the source.
If anything differs, the destination product is deleted and recreated
(Printify's update endpoint rejects payloads its own create endpoint
just accepted -- e.g. re-sending a product's own already-attached images
via PUT fails with "Provided images do not exist" -- so update-in-place
isn't reliable here). This means a re-synced product gets a new ID; if
you've published a product to a sales channel, re-running this after
editing its source will unpublish/recreate it there too.

NOT copied, because the Printify API doesn't support it (confirmed via
live testing -- see README.md "Known Printify API limitations"):
  - print_areas.*.background (custom colors get silently reset to
    #ffffff by Printify's backend on both create and update)
  - which mockup/color shows as the default preview in the editor (not
    exposed through any field the API returns)
Fix both by hand in Printify's product editor after running this.

Usage: python migrate_products_printify.py [source_shop_id] [dest_shop_id]
Defaults to SHOP_ID_1 -> SHOP_ID_2 (see printify_tools/shop_ids.py; run
get_stores_printify.py to see which shop each one actually is).

Run inside the Bitwarden-backed "PowerShell (secrets)" terminal profile
(or any shell -- PrintifyClient falls back to the vault automatically)
so PRINTIFY_API_TOKEN is available -- see README.md.
"""
import json
import sys
from typing import Any

from printify_tools import (
    SHOP_ID_1,
    SHOP_ID_2,
    PrintifyAPIError,
    PrintifyClient,
    create_product,
    delete_product,
    get_product,
    list_products,
)

source_shop_id = sys.argv[1] if len(sys.argv) > 1 else SHOP_ID_1
dest_shop_id = sys.argv[2] if len(sys.argv) > 2 else SHOP_ID_2


def to_create_payload(product: dict[str, Any]) -> dict[str, Any]:
    """Strip a GET /products/{id} response down to what POST /products.json
    (and, minus blueprint_id/print_provider_id, PUT .../products/{id}.json)
    accepts. Applying this to both a source and destination product's full
    GET response makes them directly comparable -- it drops every
    GET-only/computed field (sku, cost, timestamps, is_default, ...) that
    differs between them even when nothing meaningful changed.
    """

    def live_images(placeholder: dict[str, Any]) -> list[dict[str, Any]]:
        # A handful of old products carry orphaned layer references with no
        # backing file (empty `src`, e.g. a stray 2017-era "text_layer.svg"
        # entry) -- those aren't real images and Printify's create endpoint
        # rejects their id as nonexistent. `src` being non-empty is what
        # distinguishes a real, still-existing upload from one of these.
        return [image for image in placeholder["images"] if image.get("src")]

    def copy_image(image: dict[str, Any]) -> dict[str, Any]:
        payload = {
            "id": image["id"],
            "x": image["x"],
            "y": image["y"],
            "scale": image["scale"],
            "angle": image["angle"],
            "flipX": image.get("flipX", False),
            "flipY": image.get("flipY", False),
        }
        # A repeating/tiled design (set up in Printify's editor) carries a
        # "pattern" block (spacing/angle/offset) alongside the image -- easy
        # to miss since most images don't have one at all.
        if image.get("pattern"):
            payload["pattern"] = image["pattern"]
        return payload

    # Not every catalog variant (color/size combo) has artwork placed on it
    # -- e.g. a color nobody selected in the editor has no print_area
    # coverage at all. create tolerates listing those anyway, but update
    # rejects a "variants" entry that no print_area's variant_ids covers
    # ("Variants do not match selected blueprint and print provider").
    # Only ever send variants that are actually covered.
    covered_variant_ids = {
        variant_id for area in product["print_areas"] for variant_id in area["variant_ids"]
    }

    return {
        "title": product["title"],
        "description": product["description"],
        "blueprint_id": product["blueprint_id"],
        "print_provider_id": product["print_provider_id"],
        "tags": product.get("tags", []),
        "variants": [
            {"id": v["id"], "price": v["price"], "is_enabled": v["is_enabled"]}
            for v in product["variants"]
            if v["id"] in covered_variant_ids
        ],
        "print_areas": [
            {
                "variant_ids": area["variant_ids"],
                "background": area.get("background", "#ffffff"),
                "placeholders": [
                    {
                        "position": placeholder["position"],
                        "images": [copy_image(image) for image in live_images(placeholder)],
                    }
                    # Unused print positions (e.g. a "back" placeholder with
                    # no design placed) come back with an empty images list.
                    # Printify's create endpoint rejects an empty list rather
                    # than treating it as "nothing here" -- so drop these
                    # placeholders instead of sending them.
                    for placeholder in area["placeholders"]
                    if live_images(placeholder)
                ],
            }
            for area in product["print_areas"]
        ],
    }


def canon_sort(items: list[Any]) -> list[Any]:
    """Sort a list of dicts/lists by their canonical JSON string -- avoids
    Python's native comparison choking on dicts/None inside tuples."""
    return sorted(items, key=lambda item: json.dumps(item, sort_keys=True))


def to_comparable(payload: dict[str, Any]) -> dict[str, Any]:
    """Reduce a to_create_payload() result to what's safe to diff.

    Printify's create endpoint silently expands each print_area's
    `variant_ids` to cover the *entire* catalog (e.g. 136 submitted ->
    255 stored) regardless of what was sent -- so that field never
    round-trips identically and comparing it produces a permanent false
    "different" on every run. Disabled variants ride along with whatever
    coverage Printify assigned them, so they're not meaningful to compare
    either; only enabled (orderable) variants and their prices matter.
    `background` is excluded entirely -- Printify's backend silently
    resets any non-white background to #ffffff on both create and
    update (see README "Known Printify API limitations"), so a source
    product with a real background color can never match a copy of it;
    comparing this field would recreate those products on every run
    forever, wiping out any manual background fix made in the editor.
    """
    print_areas = [
        {
            "placeholders": canon_sort(
                [
                    {"position": ph["position"], "images": canon_sort(ph["images"])}
                    for ph in area["placeholders"]
                ]
            ),
        }
        for area in payload["print_areas"]
    ]
    return {
        **{k: payload[k] for k in ("title", "description", "blueprint_id", "print_provider_id")},
        "tags": sorted(payload["tags"]),
        "enabled_variants": sorted(
            ({"id": v["id"], "price": v["price"]} for v in payload["variants"] if v["is_enabled"]),
            key=lambda v: v["id"],
        ),
        "print_areas": canon_sort(print_areas),
    }


def list_all_products(client: PrintifyClient, shop_id: str) -> list[dict[str, Any]]:
    products: list[dict[str, Any]] = []
    page_number = 1
    while True:
        page = list_products(client, shop_id=shop_id, page=page_number, limit=50)
        products.extend(p for p in page["data"] if not p.get("is_deleted"))
        if page_number >= page["last_page"]:
            break
        page_number += 1
    return products


client = PrintifyClient()

source_products = list_all_products(client, source_shop_id)
existing_dest_by_title = {p["title"]: p["id"] for p in list_all_products(client, dest_shop_id)}

print(f"Syncing {len(source_products)} product(s) from {source_shop_id} to {dest_shop_id}...")

created_count = 0
recreated_count = 0
unchanged_count = 0
failed: list[tuple[str, str]] = []
for product in source_products:
    full_source = get_product(client, product["id"], shop_id=source_shop_id)
    desired = to_create_payload(full_source)
    dest_id = existing_dest_by_title.get(product["title"])
    try:
        if dest_id is None:
            created = create_product(client, desired, shop_id=dest_shop_id)
            print(f"CREATE {product['id']} -> {created['id']}\t{product['title']}")
            created_count += 1
        else:
            full_dest = get_product(client, dest_id, shop_id=dest_shop_id)
            if to_comparable(desired) == to_comparable(to_create_payload(full_dest)):
                print(f"OK     {product['id']} == {dest_id}\t{product['title']} (up to date)")
                unchanged_count += 1
            else:
                delete_product(client, dest_id, shop_id=dest_shop_id)
                recreated = create_product(client, desired, shop_id=dest_shop_id)
                print(f"RECREATE {product['id']} -> {recreated['id']} (was {dest_id})\t{product['title']}")
                recreated_count += 1
    except PrintifyAPIError as e:
        print(f"FAIL   {product['id']}\t{product['title']}\t{e}")
        failed.append((product["id"], product["title"]))

print(
    f"\n{created_count} created, {recreated_count} recreated, {unchanged_count} already up to date, "
    f"{len(failed)} failed (of {len(source_products)} total)."
)
if failed:
    print("Failed:")
    for product_id, title in failed:
        print(f"  {product_id}\t{title}")
