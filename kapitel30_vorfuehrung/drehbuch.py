"""Kapitel 30: Ein Drehbuch für die Vorführung beim Kunden.

Jede Szene schickt Befehle oder ändert simulierte Geräte, wartet und zeigt,
was das Haus daraus gemacht hat.
"""

import os
import time

import paho.mqtt.client as mqtt
from openhab import Items, OpenHABClient

P = os.environ.get("VSH_PRAEFIX", "muster")
TEMPO = float(os.environ.get("TEMPO", "1"))  # 2 = doppelt so lange Pausen
items = Items(
    OpenHABClient(
        os.environ.get("OPENHAB_URL", "http://localhost:8090"),
        token=os.environ.get("OPENHAB_TOKEN"),
    )
)
broker = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
broker.connect(os.environ.get("MQTT_BROKER", "localhost"))
broker.loop_start()

# (Titel, Aktionen, anzuzeigende Items) -- Aktionen:
#   ("befehl", item, wert)          Befehl wie aus der App
#   ("geraet", id, kanal, wert)     Ereignis direkt am Gerät
SZENEN = [
    ("Ausgangslage", [],
     ["Wz_Rollladen_Position", "Flur_Licht_Power", "Kue_Kaffee_Power"]),
    ("Morgens: Rollladen hoch, Kaffeemaschine an",
     [("befehl", "Wz_Rollladen_Position", "UP"),
      ("befehl", "Kue_Kaffee_Power", "ON")],
     ["Wz_Rollladen_Position", "Kue_Kaffee_Power", "Kue_Kaffee_Leistung"]),
    ("Sie kommen in den Flur",
     [("geraet", "flur_bewegung", "bewegung", "ON")],
     ["Flur_Bewegung_Bewegung", "Flur_Licht_Power"]),
    ("Rauch in der Küche!",
     [("geraet", "kue_rauch", "alarm", "ON")],
     ["Kue_Rauch_Alarm", "Wz_Licht_Power", "Wz_Rollladen_Position",
      "Kue_Kaffee_Power"]),
]  # fmt: skip


def ausfuehren(aktion):
    if aktion[0] == "befehl":
        items.sendCommand(f"{P.capitalize()}_{aktion[1]}", aktion[2])
    else:
        _, geraet_id, kanal, wert = aktion
        topic = f"{P}/{geraet_id}/{kanal}/state"
        broker.publish(topic, wert, qos=1).wait_for_publish()


for nr, (titel, aktionen, anzeigen) in enumerate(SZENEN, 1):
    print(f"Szene {nr}: {titel}")
    for aktion in aktionen:
        ausfuehren(aktion)
    time.sleep(4 * TEMPO)
    for name in anzeigen:
        wert = items.getItemState(f"{P.capitalize()}_{name}")
        print(f"     {name:<26} {wert}")
ausfuehren(("geraet", "kue_rauch", "alarm", "OFF"))  # aufräumen
broker.loop_stop()
