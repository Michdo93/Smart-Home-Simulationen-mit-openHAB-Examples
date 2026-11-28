"""Kapitel 37: Alle Häuser auf ihre Startwerte zurücksetzen.

Aktoren bekommen einen Befehl, Sensoren einen neuen State -- so, als hätte
jemand an jedem Gerät den Ausgangszustand hergestellt.
"""

import argparse
import csv
import importlib
import os
import sys

import paho.mqtt.client as mqtt
import yaml

HIER = os.path.dirname(os.path.abspath(__file__))
GERAETE = os.environ.get(
    "VSH_GERAETE", os.path.join(HIER, "..", "Virtual-Smart-Home-MQTT-Devices")
)
sys.path[:0] = [GERAETE, os.path.join(GERAETE, "geraete")]
sys.path.insert(0, os.path.join(HIER, "..", "kapitel33_haus_nach_mass"))
from geraetetypen import TYPEN  # noqa: E402

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--ziel", default="labor")
parser.add_argument("--gruppe", help="nur diese Gruppe")
args = parser.parse_args()

with open(os.path.join(args.ziel, "zugaenge.csv"), encoding="utf-8") as f:
    zugaenge = {z["konto"]: z["passwort"] for z in csv.DictReader(f)}

for datei in sorted(os.listdir(os.path.join(args.ziel, "haeuser"))):
    with open(
        os.path.join(args.ziel, "haeuser", datei), encoding="utf-8"
    ) as f:
        haus = yaml.safe_load(f)
    p = haus["praefix"]
    if args.gruppe and p != args.gruppe:
        continue
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set("lehrkraft", zugaenge["lehrkraft"])
    client.connect(haus["broker"], haus["port"])
    client.loop_start()
    anzahl = 0
    for raum in haus["raeume"]:
        for g in raum["geraete"]:
            modul = importlib.import_module(g["typ"])
            klasse = getattr(modul, TYPEN[g["typ"]][0])
            for kanal, start in klasse.kanaele.items():
                befehl = [k for k in TYPEN[g["typ"]][2] if k[0] == kanal]
                art = "command" if befehl and befehl[0][5] else "state"
                topic = f"{p}/{g['id']}/{kanal}/{art}"
                client.publish(topic, str(start), qos=1).wait_for_publish()
                anzahl += 1
    client.loop_stop()
    client.disconnect()
    print(f"{p}: {anzahl} Kanäle auf Startwerte gesetzt")
