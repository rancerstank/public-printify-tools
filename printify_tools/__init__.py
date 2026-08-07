"""Public package entry points for the Printify REST API helpers.

Importing this package gives access to the shared client and the convenience
functions for shops, catalog, products, orders, uploads, and webhooks.
"""

from .catalog import get_blueprint, list_blueprints, list_print_providers, list_variants
from .client import PrintifyAPIError, PrintifyClient
from .orders import cancel_order, create_order, get_order, list_orders
from .products import (
    create_product,
    delete_product,
    get_product,
    list_products,
    publish_product,
    update_product,
)
from .shop_ids import SHOP_ID_1, SHOP_ID_2
from .shops import disconnect_shop, list_shops
from .uploads import get_upload, list_uploads, upload_image_by_base64, upload_image_by_url
from .vault import get_vault_secret
from .webhooks import create_webhook, delete_webhook, list_webhooks

__all__ = [
    "PrintifyClient",
    "PrintifyAPIError",
    "get_vault_secret",
    "SHOP_ID_1",
    "SHOP_ID_2",
    "list_shops",
    "disconnect_shop",
    "list_blueprints",
    "get_blueprint",
    "list_print_providers",
    "list_variants",
    "list_products",
    "get_product",
    "create_product",
    "update_product",
    "delete_product",
    "publish_product",
    "list_orders",
    "get_order",
    "create_order",
    "cancel_order",
    "list_uploads",
    "get_upload",
    "upload_image_by_url",
    "upload_image_by_base64",
    "list_webhooks",
    "create_webhook",
    "delete_webhook",
]
