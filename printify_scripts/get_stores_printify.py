"""Print each connected Printify store's ID, title, and sales channel.

Run inside the Bitwarden-backed "PowerShell (secrets)" terminal profile
so PRINTIFY_API_TOKEN is available in the environment -- see README.md.
"""
from printify_tools import PrintifyClient, list_shops

client = PrintifyClient()

for shop in list_shops(client):
    print(f"{shop['id']}\t{shop['title']}\t{shop['sales_channel']}")
