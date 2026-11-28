"""Kapitel 37: Die Geräte aller Gruppen starten -- je Gruppe ein Prozess,
angemeldet mit dem Konto der Gruppe."""

import argparse
import csv
import os
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
HAUS = os.path.join(
    HIER, "..", "kapitel33_haus_nach_mass", "haus_nach_mass.py"
)

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--ziel", default="labor")
args = parser.parse_args()

with open(os.path.join(args.ziel, "zugaenge.csv"), encoding="utf-8") as f:
    zugaenge = {z["konto"]: z["passwort"] for z in csv.DictReader(f)}

prozesse = []
for datei in sorted(os.listdir(os.path.join(args.ziel, "haeuser"))):
    gruppe = datei.removesuffix(".yaml")
    umgebung = dict(
        os.environ, MQTT_USER=gruppe, MQTT_PASSWORD=zugaenge[gruppe]
    )
    pfad = os.path.join(args.ziel, "haeuser", datei)
    log = open(os.path.join(args.ziel, f"{gruppe}.log"), "w")
    prozesse.append(
        subprocess.Popen(
            [sys.executable, HAUS, pfad, "starten"],
            env=umgebung, stdout=log, stderr=subprocess.STDOUT,
        )
    )  # fmt: skip
    print(f"{gruppe}: Geräte gestartet (Log: {args.ziel}/{gruppe}.log)")
try:
    for p in prozesse:
        p.wait()
except KeyboardInterrupt:
    for p in prozesse:
        p.terminate()
