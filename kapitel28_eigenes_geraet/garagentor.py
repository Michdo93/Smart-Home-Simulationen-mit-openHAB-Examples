"""Kapitel 28: ein eigenes Gerät - Garagentor mit Lichtschranke.

Das Tor fährt 20 % pro Sekunde (0 = offen, 100 = zu). Wird die
Lichtschranke beim Schließen unterbrochen, hält es an und fährt wieder auf.
"""

import os
import sys

# das Paket vsh liegt im Submodul Virtual-Smart-Home-MQTT-Devices
HIER = os.path.dirname(os.path.abspath(__file__))
VSH = os.path.join(HIER, "..", "Virtual-Smart-Home-MQTT-Devices")
sys.path.insert(0, VSH)
from vsh import Aktor, starten  # noqa: E402


class Garagentor(Aktor):
    """Garagentor mit Lichtschranke (Aktor)."""

    standard_id = "garage_tor"
    kanaele = {"position": 100, "zustand": "zu", "lichtschranke": "frei"}
    intervall = 30.0
    schritt = 20

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ziel = None

    def befehl(self, kanal, text):
        if kanal != "position":
            print(f"  {kanal} nimmt keine Befehle an", flush=True)
            return
        ziel = {"UP": 0, "DOWN": 100}.get(text)
        if text == "STOP":
            self.anhalten("gestoppt")
        elif ziel is not None and ziel != self.states["position"]:
            motor_steht = self.ziel is None
            self.ziel = ziel
            if motor_steht:
                self.melden("zustand", "fährt")
                self.spaeter(1.0, self.fahren)

    def fahren(self):
        if self.ziel is None:
            return
        pos = self.states["position"]
        if self.ziel > pos and self.states["lichtschranke"] == "unterbrochen":
            # Sicherheit: beim Schließen nie gegen ein Hindernis fahren
            self.anhalten("Hindernis")
            self.ziel = 0
            self.melden("zustand", "fährt")
        richtung = 1 if self.ziel > pos else -1
        pos += richtung * min(self.schritt, abs(self.ziel - pos))
        self.melden("position", pos)
        if pos == self.ziel:
            self.ziel = None
            self.melden("zustand", "zu" if pos == 100 else "offen")
        else:
            self.spaeter(1.0, self.fahren)

    def anhalten(self, grund):
        self.ziel = None
        print(f"  angehalten: {grund}", flush=True)
        self.melden("zustand", grund)


if __name__ == "__main__":
    starten(Garagentor)
