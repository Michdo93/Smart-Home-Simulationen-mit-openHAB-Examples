"""Übung 1: Licht im Flur bei Bewegung, 10 s nach der Bewegung aus."""

import time

from hilfen import befehl, geraet, warte_auf, zustand


def test_licht_bei_bewegung_und_nachlauf():
    befehl("Flur_Licht_Power", "OFF")
    geraet("flur_bewegung", "bewegung", "ON")
    assert warte_auf("Flur_Licht_Power", "ON", 3), "Licht geht nicht an"
    geraet("flur_bewegung", "bewegung", "OFF")
    time.sleep(5)
    assert zustand("Flur_Licht_Power") == "ON", "Licht geht zu früh aus"
    # Toleranz: openHAB braucht unter Last manchmal einige Sekunden länger
    assert warte_auf("Flur_Licht_Power", "OFF", 12), "Licht geht nicht aus"
