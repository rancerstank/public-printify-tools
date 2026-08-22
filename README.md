# printify-tools

Python client library for the [Printify API](https://developers.printify.com/#api-usage-guidelines),
built on `requests`. The package wraps the REST API directly because there is
no official Python SDK. The function naming and module layout loosely mirror
common Printify SDK conventions for shops, catalog, products, orders, uploads,
and webhooks.

## Setup

```
pip install -e .
```

(installs the package in editable mode so `printify_tools` is importable
from anywhere in the repo, including `examples/` and `printify_scripts/`)

Never commit credentials. `PrintifyClient` resolves them in this order:
an explicit constructor argument, then the environment (populated by the
Bitwarden-backed `PowerShell (secrets)` VS Code terminal profile), then
Bitwarden Secrets Manager directly via `get_vault_secret()` (works in any
shell — it authenticates with the `BWS_ACCESS_TOKEN` Windows user env var,
no special terminal profile required).

- `PRINTIFY_API_TOKEN` — personal access token from the Printify account dashboard; stored in the `personal-api-keys` Bitwarden project under this exact key
- `PRINTIFY_SHOP_ID` — optional; required by shop-scoped calls (products, orders, uploads-related webhooks) if not passed per call. Not a secret, so no vault fallback — pass it explicitly, set it as a plain env var, or use one of the constants below

This account has two connected shops, exposed as constants in
[`printify_tools/shop_ids.py`](printify_tools/shop_ids.py) since they're
plain IDs, not secrets. The names are deliberately generic (`SHOP_ID_1`,
`SHOP_ID_2`) rather than baking in which sales channel each one is --
run [`printify_scripts/get_stores_printify.py`](printify_scripts/get_stores_printify.py)
to see each shop's title and sales channel live from the API:

- `SHOP_ID_1` = 0 (placeholder -- run get_stores_printify.py for your real IDs)
- `SHOP_ID_2` = 0 (placeholder -- run get_stores_printify.py for your real IDs)

## Usage

```python
from printify_tools import SHOP_ID_1, PrintifyClient, list_shops, list_products

client = PrintifyClient()
shops = list_shops(client)
products = list_products(client, shop_id=SHOP_ID_1)
```

See [examples/example_usage.py](examples/example_usage.py) for a runnable
example, [printify_scripts/migrate_products_printify.py](printify_scripts/migrate_products_printify.py)
for a full product-migration script, and [printify_tools/](printify_tools/)
for the complete set of call helpers.

For endpoints not covered by a helper, use `client.get/post/put/delete(path, ...)`
directly with any path from the [API reference](https://developers.printify.com/).

## Module overview

- [printify_tools/client.py](printify_tools/client.py): shared authenticated HTTP client and error handling.
- [printify_tools/catalog.py](printify_tools/catalog.py): catalog lookups such as blueprints and print providers.
- [printify_tools/products.py](printify_tools/products.py): create, read, update, delete, and publish products for a shop.
- [printify_tools/orders.py](printify_tools/orders.py): order listing, retrieval, creation, and cancellation helpers.
- [printify_tools/shops.py](printify_tools/shops.py): connected-shop management helpers.
- [printify_tools/uploads.py](printify_tools/uploads.py): image upload helpers for remote URLs or base64 content.
- [printify_tools/webhooks.py](printify_tools/webhooks.py): webhook create/list/delete helpers for a shop.
- [printify_tools/shop_ids.py](printify_tools/shop_ids.py): account-specific shop ID constants used by the scripts.
- [printify_tools/vault.py](printify_tools/vault.py): Bitwarden-backed secret lookup fallback.

## Known Printify API limitations (discovered via `migrate_products_printify.py`)

Confirmed by testing directly against the live API (create *and* update,
with a fresh `GET` afterward to check what actually persisted, not just
what the response echoed back):

- **Print-area `background` color cannot be set via the API at all.**
  Both `POST /products.json` and `PUT /products/{id}.json` accept a
  non-white `background` and echo it back in the response, but a
  follow-up `GET` shows Printify's backend silently reset it to
  `#ffffff`. This isn't a payload bug -- there's no known field or
  request shape that makes it stick. Set it manually in Printify's
  product editor.
- **The "default" mockup image/color shown in the editor isn't stored
  in any field the API exposes.** Neither `variant.is_default` nor the
  top-level `images[].is_default` (mockup-level) flag reliably matches
  what actually shows as the default preview -- confirmed by checking a
  *source* product where neither flag pointed to the color that was
  actually shown as default. Also, `variant.is_default` cannot be
  changed via `update_product`; Printify auto-assigns it and silently
  ignores any value you send. Set the default mockup manually.
- **`print_areas.*.variant_ids` gets silently expanded on create.**
  Submit coverage for 136 of a product's 255 catalog variants and
  Printify stores coverage for all 255 anyway. Don't diff this field
  when checking whether a copy is up to date -- it will never match.
- **`update_product` (PUT) is less forgiving than `create_product`
  (POST) about images.** Re-submitting a product's own already-attached,
  already-valid images via PUT can fail with `Provided images do not
  exist` even though a byte-for-byte-identical POST would succeed. For
  copies that need to change, delete + recreate is more reliable than
  update-in-place.

## Rate limits

Per Printify's current usage guidelines: 600 requests/minute globally,
100 requests/minute for catalog endpoints, 200 requests/30 minutes for
product publishing, and error responses must stay under 5% of total
requests. This library does not retry or throttle automatically —
handle `PrintifyAPIError` (raised on non-2xx responses, exposes
`status_code`) at the call site.

## Packaging CI (template)

`.github/workflows/build-matrix.yml` is a not-yet-wired template that builds
a Tkinter/PyInstaller GUI script into Windows/macOS/Linux binaries via a
matrix build. This repo is a client library, not a GUI app, so the workflow
only runs manually and fails fast with a config-needed message — fill in
`ENTRY_SCRIPT`/`APP_NAME` if a GUI script ever gets added here. The working
reference implementation lives in `rancerstank/network-tools`
(`.github/workflows/build-matrix.yml`), built for its FortiGate debug-flow
GUI tool.
