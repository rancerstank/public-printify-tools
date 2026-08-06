"""List every product in a Printify store, paginating through all pages.

Usage: python get_products_printify.py [shop_id]
Defaults to SHOP_ID_1 if no shop_id is given (see printify_tools/shop_ids.py;
run get_stores_printify.py to see which shop each one actually is).

Run inside the Bitwarden-backed "PowerShell (secrets)" terminal profile
(or any shell -- PrintifyClient falls back to the vault automatically)
so PRINTIFY_API_TOKEN is available -- see README.md.
"""
import sys

from printify_tools import SHOP_ID_1, PrintifyClient, list_products

shop_id = sys.argv[1] if len(sys.argv) > 1 else SHOP_ID_1

client = PrintifyClient()

page_number = 1
total = 0
while True:
    page = list_products(client, shop_id=shop_id, page=page_number, limit=50)
    for product in page["data"]:
        print(f"{product['id']}\t{product['title']}\t{'visible' if product['visible'] else 'hidden'}")
    total += len(page["data"])
    if page_number >= page["last_page"]:
        break
    page_number += 1

print(f"\n{total} product(s) in shop {shop_id}", file=sys.stderr)
