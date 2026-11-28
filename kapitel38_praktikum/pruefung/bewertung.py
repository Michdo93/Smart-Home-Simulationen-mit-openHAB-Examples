"""Kapitel 38: Alle Übungen einer Gruppe prüfen und Punkte vergeben.

GRUPPE=gruppe1 python3 bewertung.py
"""

import os
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
UEBUNGEN = [
    ("1 Bewegung und Licht", "test_u1_bewegung.py", 2),
    ("2 Rauchalarm", "test_u2_rauchalarm.py", 2),
    ("3 Hausbericht (REST)", "test_u3_bericht.py", 2),
    ("4 Kaffeewächter (SSE)", "test_u4_kaffee.py", 2),
    ("5 Briefkasten (Gerät)", "test_u5_briefkasten.py", 2),
]

gruppe = os.environ.get("GRUPPE", "gruppe1")
summe = gesamt = 0
print(f"Bewertung {gruppe}")
for titel, datei, punkte in UEBUNGEN:
    lauf = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         os.path.join(HIER, datei)],
        capture_output=True, text=True,
    )  # fmt: skip
    ok = lauf.returncode == 0
    summe += punkte if ok else 0
    gesamt += punkte
    grund = ""
    if not ok:  # erste Zeile mit "AssertionError" oder "Error" zeigen
        fehler = [z for z in lauf.stdout.splitlines() if z.startswith("E ")]
        grund = fehler[0][2:].strip()[:46] if fehler else "Fehler"
    print(f"  {titel:<24} {punkte if ok else 0}/{punkte}  {grund}")
print(f"  {'Summe':<24} {summe}/{gesamt}")
