"""Übung 5 (Musterlösung): ein simulierter Briefkasten.

post:   ja / nein   (liegt Post im Kasten?)
klappe: auf / zu    (Einwurfklappe)
"""

import os
import random
import sys

sys.path.insert(0, os.environ.get("VSH_GERAETE", "."))
from vsh import Sensor, starten  # noqa: E402


class Briefkasten(Sensor):
    standard_id = "briefkasten"
    kanaele = {"post": "nein", "klappe": "zu"}
    intervall = 10.0

    def zufall(self):
        if random.random() < 0.1:  # der Briefträger kommt
            self.melden("klappe", "auf")
            self.melden("post", "ja")
            self.melden("klappe", "zu")


if __name__ == "__main__":
    starten(Briefkasten)
