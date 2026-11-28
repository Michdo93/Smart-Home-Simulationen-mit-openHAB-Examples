"""Kapitel 35: Ein Programm, das auf Ereignisse im Haus reagiert -- wie eine
Regel, aber außerhalb von openHAB."""

import os
import time

from openhab import Events, Items, iterSSEEvents

from verbindung import verbinden

LAUFZEIT = float(os.environ.get("LAUFZEIT", "0"))  # 0 = unbegrenzt

client = verbinden()
items = Items(client)
start = time.monotonic()


def zeit() -> str:
    return time.strftime("%H:%M:%S")


print(f"{zeit()} Wächter läuft")
with Events(client).getEvents("openhab/items/*/statechanged") as strom:
    for e in iterSSEEvents(strom, includeAlive=True):
        if LAUFZEIT and time.monotonic() - start > LAUFZEIT:
            break
        if "topic" not in e:  # Lebenszeichen
            continue
        name = e["topic"].split("/")[2]
        wert = e["payload"]["value"]
        if name == "MQ_Kueche_Rauchalarm" and wert == "ON":
            print(f"{zeit()} Rauch in der Küche! Rollladen hoch, Licht an")
            items.sendCommand("MQ_Wohnzimmer_Rollladen_Position", "UP")
            items.sendCommand("MQ_Diele_Licht", "ON")
        elif name == "MQ_Wohnzimmer_Fenster_Kontakt":
            soll = items.getItemState("MQ_Wohnzimmer_Soll")
            print(f"{zeit()} Fenster {wert}, Soll-Temperatur {soll}")
