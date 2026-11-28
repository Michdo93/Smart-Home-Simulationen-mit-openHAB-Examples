"""Kapitel 35: Das Haus mit Sätzen steuern -- der Anfang eines Chatbots."""

import sys

from openhab import Voice

from verbindung import verbinden

voice = Voice(verbinden())
for satz in sys.stdin:
    satz = satz.strip()
    if not satz:
        continue
    antwort = voice.interpretText(satz, language="de")
    if isinstance(antwort, dict):  # Fehler oder "OK" ohne Text
        antwort = antwort.get("error", antwort.get("message"))
    print(f"> {satz}\n  {antwort}")
