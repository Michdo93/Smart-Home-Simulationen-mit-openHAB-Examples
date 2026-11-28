"""Übung 4: Kaffeewächter -- nach 15 s Laufzeit ausschalten."""

import os
import subprocess
import sys
import time

from hilfen import GRUPPE, befehl, warte_auf, zustand

PROGRAMM = os.path.join(os.environ.get("ABGABE", "."), "kaffeewaechter.py")


def test_waechter_schaltet_aus():
    befehl("Kue_Kaffee_Power", "OFF")
    waechter = subprocess.Popen([sys.executable, PROGRAMM, GRUPPE])
    try:
        time.sleep(3)  # Programm verbinden lassen
        befehl("Kue_Kaffee_Power", "ON")
        time.sleep(10)
        assert zustand("Kue_Kaffee_Power") == "ON", "zu früh aus"
        assert warte_auf("Kue_Kaffee_Power", "OFF", 10), "nicht aus"
    finally:
        waechter.terminate()
