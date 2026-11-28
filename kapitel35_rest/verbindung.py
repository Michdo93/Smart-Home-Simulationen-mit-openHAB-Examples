"""Kapitel 35: gemeinsame Verbindung für alle Programme dieses Kapitels."""

import os

from openhab import OpenHABClient

URL = os.environ.get("OPENHAB_URL", "http://localhost:8090")
TOKEN = os.environ.get("OPENHAB_TOKEN")


def verbinden() -> OpenHABClient:
    client = OpenHABClient(URL, token=TOKEN)
    if not client.isLoggedIn:
        raise SystemExit(f"Keine Verbindung zu {URL}")
    return client
