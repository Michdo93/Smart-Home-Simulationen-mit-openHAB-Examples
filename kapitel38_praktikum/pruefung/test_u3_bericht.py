"""Übung 3: Hausbericht über die REST API."""

import os
import subprocess
import sys

from hilfen import GRUPPE, befehl, geraet, warte_auf

PROGRAMM = os.path.join(os.environ.get("ABGABE", "."), "hausbericht.py")


def test_bericht_nennt_lichter_und_fenster():
    befehl("Wz_Licht_Power", "ON")
    befehl("Flur_Licht_Power", "OFF")
    geraet("kue_fenster", "zustand", "auf")
    warte_auf("Kue_Fenster_Zustand", "OPEN")
    try:
        lauf = subprocess.run(
            [sys.executable, PROGRAMM, GRUPPE],
            capture_output=True, text=True, timeout=30,
        )  # fmt: skip
        zeilen = lauf.stdout.splitlines()
        assert "an: Deckenlicht" in zeilen
        assert "an: Licht" not in zeilen  # Flurlicht ist aus
        assert "offen: Fenster" in zeilen
    finally:
        geraet("kue_fenster", "zustand", "zu")
