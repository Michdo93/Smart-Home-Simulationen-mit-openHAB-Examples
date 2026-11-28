"""Übung 5: ein eigenes Gerät -- der Briefkasten."""

from hilfen import geraet, thing_online, warte_auf, zustand


def test_briefkasten_online():
    assert thing_online("briefkasten"), "Thing briefkasten nicht ONLINE"


def test_post_wird_gemeldet():
    geraet("briefkasten", "post", "ja")
    assert warte_auf("Briefkasten_Post", "ON"), "Post nicht als ON"
    geraet("briefkasten", "post", "nein")
    assert warte_auf("Briefkasten_Post", "OFF"), "leer nicht als OFF"
    assert zustand("Briefkasten_Klappe") in ("OPEN", "CLOSED")
