"""Known Printify shop IDs for this account.

Not secrets -- plain constants, not sourced from the environment or vault.
Deliberately generic names: run `printify_scripts/get_stores_printify.py`
to see each shop's title and sales channel (Etsy, storefront, etc.) --
that's the source of truth for which ID is which, so nothing here needs
to hardcode business-specific naming. Update these if a shop is added,
removed, or reconnected (reconnecting a shop issues it a new ID).
"""
#storefront name
SHOP_ID_1 = 0 # <-- put your own shop ID here (see get_stores_printify.py)
#storefront name
SHOP_ID_2 = 0 # <-- put your own shop ID here (see get_stores_printify.py)
