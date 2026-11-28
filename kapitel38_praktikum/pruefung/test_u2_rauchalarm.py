"""Übung 2: Rauchalarm -- alle Lichter an, Rollladen hoch."""

from hilfen import befehl, geraet, warte_auf


def test_rauchalarm():
    for name, wert in (("Wz_Licht_Power", "OFF"), ("Flur_Licht_Power", "OFF"),
                       ("Wz_Stehlampe_Helligkeit", 0),
                       ("Wz_Rollladen_Position", 60)):  # fmt: skip
        befehl(name, wert)
    warte_auf("Wz_Rollladen_Position", "60", 8)
    try:
        geraet("kue_rauch", "alarm", "ON")
        assert warte_auf("Wz_Licht_Power", "ON"), "Deckenlicht aus"
        assert warte_auf("Flur_Licht_Power", "ON"), "Flurlicht aus"
        assert warte_auf("Wz_Stehlampe_Helligkeit", "100"), "Stehlampe"
        assert warte_auf("Wz_Rollladen_Position", "0", 9), "Rollladen"
    finally:
        geraet("kue_rauch", "alarm", "OFF")
