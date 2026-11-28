"""Übung 4 (Musterlösung): Kaffeemaschine nach 15 s Laufzeit ausschalten.

python3 kaffeewaechter.py gruppe1
"""

import os
import sys
import threading

from openhab import Events, Items, OpenHABClient, iterSSEEvents

ITEM = sys.argv[1].capitalize() + "_Kue_Kaffee_Power"
LAUFZEIT = 15  # Sekunden; im echten Haus eher 30 Minuten

client = OpenHABClient(
    os.environ.get("OPENHAB_URL", "http://localhost:8090"),
    token=os.environ.get("OPENHAB_TOKEN"),
)
items = Items(client)
timer = None


def ausschalten():
    print("Laufzeit vorbei: aus", flush=True)
    items.sendCommand(ITEM, "OFF")


with Events(client).getEvents(f"openhab/items/{ITEM}/statechanged") as s:
    for e in iterSSEEvents(s):
        if timer:
            timer.cancel()
        if e["payload"]["value"] == "ON":
            timer = threading.Timer(LAUFZEIT, ausschalten)
            timer.start()
