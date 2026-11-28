"""Kapitel 35: Einen Befehl senden und verfolgen, wie das Gerät ihn
umsetzt."""

import sys
import threading
import time

from openhab import Events, Items, iterSSEEvents

from verbindung import verbinden

ITEM = "MQ_Wohnzimmer_Rollladen_Position"
ziel = sys.argv[1] if len(sys.argv) > 1 else "50"

client = verbinden()
items = Items(client)
print(f"{ITEM} steht auf {items.getItemState(ITEM)} %")


def senden() -> None:
    time.sleep(1)  # erst zuhören, dann senden
    print(f"{time.strftime('%H:%M:%S')} Befehl {ziel}")
    items.sendCommand(ITEM, ziel)


threading.Thread(target=senden, daemon=True).start()
with Events(client).getEvents(f"openhab/items/{ITEM}/statechanged") as strom:
    for e in iterSSEEvents(strom):
        wert = e["payload"]["value"]
        print(f"{time.strftime('%H:%M:%S')} Zustand {wert} %")
        if wert == ziel:
            break
