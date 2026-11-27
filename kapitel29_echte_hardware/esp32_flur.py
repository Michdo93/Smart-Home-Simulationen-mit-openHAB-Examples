"""Kapitel 29: Taster und LED an einem ESP32 mit MicroPython.

Gleiches Topic-Schema wie die simulierten Geräte. Als main.py auf den
ESP32 kopieren; WLAN und Broker unten eintragen.
Hinweis: Auf echter Hardware nicht getestet (siehe Buch).
"""

import time

import network
from machine import Pin
from umqtt.simple import MQTTClient

WLAN_NAME = "MeinWLAN"
WLAN_PASSWORT = "..."
BROKER = "192.168.1.10"
GERAET = "esp32_flur"

TASTER = Pin(0, Pin.IN, Pin.PULL_UP)   # BOOT-Taster vieler ESP32-Boards
LED = Pin(2, Pin.OUT)                  # eingebaute LED vieler Boards


def topic(kanal, richtung=None):
    teile = ["vsh", GERAET, kanal] + ([richtung] if richtung else [])
    return "/".join(teile).encode()


def wlan_verbinden():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(WLAN_NAME, WLAN_PASSWORT)
    while not wlan.isconnected():
        time.sleep(0.5)


def bei_nachricht(thema, nachricht):
    if thema == topic("licht", "command") and nachricht in (b"ON", b"OFF"):
        LED.value(1 if nachricht == b"ON" else 0)
        # State aus der Hardware lesen und melden
        state = b"ON" if LED.value() else b"OFF"
        client.publish(topic("licht", "state"), state, retain=True, qos=1)


wlan_verbinden()
client = MQTTClient(GERAET, BROKER, keepalive=30)
client.set_last_will(topic("status"), b"offline", retain=True, qos=1)
client.set_callback(bei_nachricht)
client.connect()
client.publish(topic("status"), b"online", retain=True, qos=1)
client.publish(topic("licht", "state"), b"OFF", retain=True, qos=1)
client.subscribe(topic("licht", "command"), qos=1)

alt = TASTER.value()
while True:
    client.check_msg()               # Befehle abholen, ohne zu blockieren
    neu = TASTER.value()
    if neu != alt:                   # Taster ist gegen Masse geschaltet
        time.sleep_ms(30)            # Prellen abwarten
        if TASTER.value() == neu:
            state = b"ON" if neu == 0 else b"OFF"
            client.publish(topic("taster", "state"), state, retain=True)
            alt = neu
    time.sleep_ms(20)
