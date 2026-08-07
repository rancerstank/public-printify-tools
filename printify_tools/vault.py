"""Bitwarden Secrets Manager lookup, used when a credential isn't already
present in the environment (e.g. running outside the "PowerShell (secrets)"
VS Code terminal profile).

Shells out to the `bws` CLI, which authenticates using the `BWS_ACCESS_TOKEN`
Windows user environment variable already set up on this machine.
"""
from __future__ import annotations

import json
import subprocess

PERSONAL_API_KEYS_PROJECT_ID = """ # <-- put your own Bitwarden access token in quotes."


def get_vault_secret(key: str, project_id: str = PERSONAL_API_KEYS_PROJECT_ID) -> str:
    """Fetch a secret's value by its key name from Bitwarden Secrets Manager."""
    result = subprocess.run(
        ["bws", "secret", "list", project_id],
        capture_output=True,
        text=True,
        check=True,
    )
    for secret in json.loads(result.stdout):
        if secret["key"] == key:
            return secret["value"]
    raise KeyError(f"No secret named {key!r} in Bitwarden project {project_id}")
