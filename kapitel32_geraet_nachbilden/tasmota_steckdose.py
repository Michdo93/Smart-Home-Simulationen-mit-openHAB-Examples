"""Kapitel 32: eine Steckdose mit Tasmota-Firmware nachbilden.

Topics und Nachrichten folgen dem Schema von Tasmota:
    cmnd/<topic>/POWER    Befehl: ON, OFF, TOGGLE oder leer (Abfrage)
    stat/<topic>/POWER    Antwort: ON oder OFF
    stat/<topic>/RESULT   Antwort als JSON: {"POWER":"ON"}
    tele/<topic>/STATE    regelmäßig: Uptime, POWER, WLAN
    tele/<topic>/SENSOR   regelmäßig: Energiemessung als JSON
    tele/<topic>/LWT      Online / Offline (Last Will, retained)
"""

import argparse
import json
import os
import random
import threading
import time
from datetime import datetime

import paho.mqtt.client as mqtt

teile = argparse.ArgumentParser(description=__doc__.splitlines()[0])
teile.add_argument("--topic", default="tasmota_wz")
teile.add_argument(
    "--broker", default=os.environ.get("MQTT_BROKER", "localhost")
)
teile.add_argument("--port", type=int, default=1883)
teile.add_argument("--teleperiod", type=float, default=300.0)
teile.add_argument("--power-retain", action="store_true")
args = teile.parse_args()

T = args.topic
power = "OFF"
total = 3.142  # kWh seit Inbetriebnahme
start = time.time()
letzte = time.time()


def kompakt(daten):
    """JSON ohne Leerzeichen, wie Tasmota es sendet."""
    return json.dumps(daten, separators=(",", ":"))


def jetzt():
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def uptime():
    s = int(time.time() - start)
    tage, rest = divmod(s, 86400)
    return f"{tage}T{time.strftime('%H:%M:%S', time.gmtime(rest))}"


def schalten(neu):
    global power
    power = neu
    client.publish(
        f"stat/{T}/RESULT",
        kompakt({"POWER": power}),
    )
    client.publish(f"stat/{T}/POWER", power, retain=args.power_retain)
    print(f"{time.strftime('%H:%M:%S')} POWER = {power}", flush=True)


def telemetrie():
    global total, letzte
    leistung = (
        round(60 + random.uniform(-1.5, 1.5), 1) if power == "ON" else 0
    )
    total += leistung * (time.time() - letzte) / 3_600_000
    letzte = time.time()
    spannung = round(230 + random.uniform(-2, 2))
    state = {
        "Time": jetzt(),
        "Uptime": uptime(),
        "POWER": power,
        "Wifi": {"RSSI": 76, "Signal": -62},
    }
    sensor = {
        "Time": jetzt(),
        "ENERGY": {
            "Total": round(total, 3),
            "Power": leistung,
            "Voltage": spannung,
            "Current": round(leistung / spannung, 3),
        },
    }
    client.publish(f"tele/{T}/STATE", kompakt(state))
    client.publish(f"tele/{T}/SENSOR", kompakt(sensor))


def bei_verbindung(client, userdata, flags, reason_code, properties):
    client.publish(f"tele/{T}/LWT", "Online", qos=1, retain=True)
    client.subscribe(f"cmnd/{T}/POWER", qos=1)
    telemetrie()


def bei_nachricht(client, userdata, msg):
    befehl = msg.payload.decode().strip().upper()
    if befehl in ("ON", "1"):
        schalten("ON")
    elif befehl in ("OFF", "0"):
        schalten("OFF")
    elif befehl in ("TOGGLE", "2"):
        schalten("OFF" if power == "ON" else "ON")
    elif befehl == "":  # Abfrage: nur antworten
        schalten(power)


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=T)
client.will_set(f"tele/{T}/LWT", "Offline", qos=1, retain=True)
client.on_connect = bei_verbindung
client.on_message = bei_nachricht
client.connect(args.broker, args.port, keepalive=30)
client.loop_start()
print(f"Tasmota-Steckdose {T} an {args.broker}:{args.port}", flush=True)
ende = threading.Event()
try:
    while not ende.wait(args.teleperiod):
        telemetrie()
except KeyboardInterrupt:
    pass
finally:
    client.publish(
        f"tele/{T}/LWT", "Offline", qos=1, retain=True
    ).wait_for_publish(2)
    client.disconnect()
