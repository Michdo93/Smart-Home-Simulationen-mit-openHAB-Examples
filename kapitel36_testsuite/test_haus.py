"""Kapitel 36: Das simulierte Haus mit openhab-test-suite prüfen."""
import os
import time

import paho.mqtt.publish as publish
import pytest
from openhab_test_suite import ItemTester, ThingTester

GERAETE = [
    "wohnzimmer_klima", "wohnzimmer_fenster", "diele_bewegung",
    "kueche_rauchmelder", "technik_stromzaehler", "garten_wetter",
    "diele_lampe", "schlafzimmer_dimmer", "wohnzimmer_farblampe",
    "wohnzimmer_steckdose", "wohnzimmer_rollladen",
    "wohnzimmer_thermostat", "diele_tuerschloss", "bad_waschmaschine",
]  # fmt: skip
BROKER = os.environ.get("MQTT_BROKER", "localhost")


@pytest.fixture(scope="module")
def items(client):
    return ItemTester(client)


@pytest.mark.parametrize("geraet", GERAETE)
def test_geraet_online(client, geraet):
    uid = f"mqtt:topic:vsh:{geraet}"
    assert ThingTester(client).isThingOnline(uid), f"{uid} nicht ONLINE"


def test_lampe_bestaetigt(items):
    assert items.testSwitch("MQ_Diele_Licht", "ON", expectedState="ON")
    assert items.testSwitch("MQ_Diele_Licht", "OFF", expectedState="OFF")


def test_dimmer(items):
    assert items.testDimmer(
        "MQ_Schlafzimmer_Helligkeit", "40", expectedState="40"
    )


def test_rollladen_braucht_zeit(items):
    # 10 % pro Sekunde: 30 % sind nach etwa drei Sekunden erreicht
    assert items.testRollershutter(
        "MQ_Wohnzimmer_Rollladen_Position", "30", expectedState="30",
        timeout=8,
    )  # fmt: skip


def test_rauchalarm_schaltet_licht(items):
    items.testSwitch("MQ_Diele_Licht", "OFF", expectedState="OFF")
    topic = "vsh/kueche_rauchmelder/alarm/state"
    publish.single(topic, "ON", qos=1, retain=True, hostname=BROKER)
    try:
        ende = time.monotonic() + 5
        while not items.checkItemHasState("MQ_Diele_Licht", "ON"):
            assert time.monotonic() < ende, "Licht nach 5 s nicht an"
            time.sleep(0.2)
    finally:
        publish.single(topic, "OFF", qos=1, retain=True, hostname=BROKER)
