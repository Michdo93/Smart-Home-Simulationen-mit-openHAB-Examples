"""Kapitel 38: Hilfen für die Prüfungen -- Verbindung, Items, Geräte."""

import csv
import os
import time

import paho.mqtt.publish as publish
from openhab import Items, OpenHABClient, Things

GRUPPE = os.environ.get("GRUPPE", "gruppe1")
P = GRUPPE.capitalize()  # Vorsilbe der Items, z. B. Gruppe1_
LABOR = os.environ.get("LABOR", "labor")  # Ausgabe von labor_einrichten.py

client = OpenHABClient(
    os.environ.get("OPENHAB_URL", "http://localhost:8090"),
    token=os.environ.get("OPENHAB_TOKEN"),
)
items, things = Items(client), Things(client)

with open(os.path.join(LABOR, "zugaenge.csv"), encoding="utf-8") as f:
    _pw = {z["konto"]: z["passwort"] for z in csv.DictReader(f)}
_auth = {"username": "lehrkraft", "password": _pw["lehrkraft"]}
_port = int(os.environ.get("LABOR_PORT", 1884))


def zustand(name):
    return items.getItemState(f"{P}_{name}")


def befehl(name, wert):
    items.sendCommand(f"{P}_{name}", str(wert))


def geraet(geraet_id, kanal, wert):
    """Ändert einen State direkt am simulierten Gerät (als Lehrkraft)."""
    topic = f"{GRUPPE}/{geraet_id}/{kanal}/state"
    publish.single(topic, str(wert), qos=1, port=_port, auth=_auth)


def warte_auf(name, wert, sekunden=5.0):
    """True, sobald das Item den Wert hat; False nach Ablauf der Zeit."""
    ende = time.monotonic() + sekunden
    while time.monotonic() < ende:
        if zustand(name) == str(wert):
            return True
        time.sleep(0.25)
    return False


def thing_online(geraet_id):
    uid = f"mqtt:topic:{GRUPPE}:{geraet_id}"
    return things.getThingStatus(uid).get("status") == "ONLINE"
