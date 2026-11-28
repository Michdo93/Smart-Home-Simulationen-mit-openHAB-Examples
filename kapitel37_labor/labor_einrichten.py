"""Kapitel 37: Aus einer Kursbeschreibung ein Labor erzeugen.

Für jede Gruppe: Things, Items und Sitemap mit eigener Vorsilbe,
dazu Broker-Konten, Zugriffsregeln (ACL) und eine Liste der Zugänge.
"""

import argparse
import csv
import os
import secrets
import subprocess
import sys

import yaml

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "..", "kapitel33_haus_nach_mass"))
from haus_nach_mass import erzeugen  # noqa: E402

ACL = """# erzeugt von labor_einrichten.py
# openHAB und Lehrkraft dürfen alles
user openhab
topic readwrite #
user lehrkraft
topic readwrite #

# jede Gruppe nur unter ihrer eigenen Vorsilbe
pattern readwrite %u/#
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kurs")
    parser.add_argument("--ziel", default="labor")
    args = parser.parse_args()
    with open(args.kurs, encoding="utf-8") as f:
        kurs = yaml.safe_load(f)
    basis = os.path.dirname(os.path.abspath(args.kurs))
    with open(os.path.join(basis, kurs["haus"]), encoding="utf-8") as f:
        haus = yaml.safe_load(f)

    # Zugänge: ein zufälliges Passwort je Konto
    konten = ["openhab", "lehrkraft"] + kurs["gruppen"]
    zugaenge = {k: secrets.token_urlsafe(9) for k in konten}
    for ordner in ("openhab", "mosquitto", "haeuser"):
        os.makedirs(os.path.join(args.ziel, ordner), exist_ok=True)

    for gruppe in kurs["gruppen"]:
        h = dict(haus, praefix=gruppe, name=f"{haus['name']} ({gruppe})")
        h.update(broker=kurs["broker"], port=kurs["port"])
        # für die Geräte der Gruppe (labor_starten.py)
        with open(os.path.join(args.ziel, "haeuser", f"{gruppe}.yaml"),
                  "w", encoding="utf-8") as f:  # fmt: skip
            yaml.safe_dump(h, f, allow_unicode=True, sort_keys=False)
        # für openHAB: Bridge meldet sich als "openhab" an
        h.update(benutzer="openhab", passwort=zugaenge["openhab"])
        erzeugen(h, os.path.join(args.ziel, "openhab"))

    mosq = os.path.join(args.ziel, "mosquitto")
    with open(os.path.join(mosq, "acl"), "w", encoding="utf-8") as f:
        f.write(ACL)
    passwd = os.path.join(mosq, "passwd")
    for nr, (konto, passwort) in enumerate(zugaenge.items()):
        neu = ["-c"] if nr == 0 else []  # -c legt die Datei neu an
        subprocess.run(
            ["mosquitto_passwd", *neu, "-b", passwd, konto, passwort],
            check=True,
        )
    with open(os.path.join(args.ziel, "zugaenge.csv"), "w",
              newline="", encoding="utf-8") as f:  # fmt: skip
        csv.writer(f).writerows([["konto", "passwort"], *zugaenge.items()])
    print(f"{len(kurs['gruppen'])} Gruppen, {len(konten)} Broker-Konten")
    print(f"Zugänge: {args.ziel}/zugaenge.csv (nicht weitergeben!)")


if __name__ == "__main__":
    main()
