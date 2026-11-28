"""Kapitel 36: gemeinsame Verbindung für alle Tests."""
import os

import pytest
from openhab import OpenHABClient


@pytest.fixture(scope="session")
def client():
    c = OpenHABClient(
        os.environ.get("OPENHAB_URL", "http://localhost:8090"),
        token=os.environ.get("OPENHAB_TOKEN"),
        timeout=10,
    )
    if not c.isLoggedIn:
        pytest.exit("openHAB nicht erreichbar", returncode=2)
    return c
