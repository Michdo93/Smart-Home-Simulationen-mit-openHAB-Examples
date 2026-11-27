"""Kapitel 27: Szenarien automatisch prüfen.

Sensoren werden über MQTT gesetzt (wie mit --set), Ergebnisse über die
REST-API von openHAB geprüft. Zugang aus Umgebungsvariablen:

    OPENHAB_URL    z. B. http://localhost:8080
    OPENHAB_TOKEN  API-Token aus der Main UI
    MQTT_BROKER    Vorgabe localhost
"""

import os
import sys
import time
import urllib.request

import paho.mqtt.client as mqtt

URL = os.environ.get("OPENHAB_URL", "http://localhost:8080")
TOKEN = os.environ["OPENHAB_TOKEN"]
BROKER = os.environ.get("MQTT_BROKER", "localhost")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="szenarien")
client.connect(BROKER)
client.loop_start()


def rest(methode, pfad, text=None):
    anfrage = urllib.request.Request(
        f"{URL}/rest/items/{pfad}",
        data=text.encode() if text is not None else None,
        method=methode,
        headers={"Authorization": f"Bearer {TOKEN}",
                 "Content-Type": "text/plain"},
    )
    with urllib.request.urlopen(anfrage, timeout=10) as antwort:
        return antwort.read().decode()


def befehl(item, wert):
    rest("POST", item, wert)


def zustand(item):
    return rest("GET", f"{item}/state")


def aktualisieren(item, wert):
    rest("PUT", f"{item}/state", wert)


def melden(topic, text, retain=True):
    """Wie --set: eine State-Nachricht im Namen eines Geräts."""
    client.publish(f"vsh/{topic}", text, qos=1, retain=retain)


def warte(item, erwartet, sekunden=5.0):
    """Wartet, bis das Item den erwarteten State hat."""
    ende = time.time() + sekunden
    while time.time() < ende:
        if zustand(item) == erwartet:
            return True
        time.sleep(0.25)
    return False


def bleibt(item, erwartet, sekunden=3.0):
    """Prüft, dass ein Item seinen State eine Weile behält."""
    ende = time.time() + sekunden
    while time.time() < ende:
        if zustand(item) != erwartet:
            return False
        time.sleep(0.25)
    return True


# ------------------------------------------------------------ Szenarien
def licht_bei_dunkelheit():
    befehl("MQ_Diele_Licht", "OFF")
    melden("diele_bewegung/helligkeit/state", "20")
    melden("diele_bewegung/bewegung/state", "ON")
    return warte("MQ_Diele_Licht", "ON")


def kein_licht_bei_helligkeit():
    melden("diele_bewegung/bewegung/state", "OFF")
    befehl("MQ_Diele_Licht", "OFF")
    time.sleep(1)
    melden("diele_bewegung/helligkeit/state", "300")
    melden("diele_bewegung/bewegung/state", "ON")
    return bleibt("MQ_Diele_Licht", "OFF")


def fenster_senkt_heizung():
    befehl("MQ_Wohnzimmer_Soll", "21 °C")
    warte("MQ_Wohnzimmer_Soll", "21 °C")
    melden("wohnzimmer_fenster/zustand/state", "auf")
    gesenkt = warte("MQ_Wohnzimmer_Soll", "12 °C")
    melden("wohnzimmer_fenster/zustand/state", "zu")
    return gesenkt and warte("MQ_Wohnzimmer_Soll", "21 °C")


def scharf_mit_offenem_fenster():
    befehl("SZ_Alarm_Modus", "aus")
    melden("wohnzimmer_fenster/zustand/state", "auf")
    time.sleep(1)
    befehl("SZ_Alarm_Modus", "scharf")
    abgelehnt = warte("SZ_Alarm_Modus", "aus")
    melden("wohnzimmer_fenster/zustand/state", "zu")
    return abgelehnt


# ------------------------------------------------------------ Fehler
def schloss_klemmt():
    """Fehler: Das Schloss meldet beim Scharfschalten 'blockiert'."""
    melden("diele_bewegung/bewegung/state", "OFF")
    aktualisieren("SZ_Meldung", "-")  # alte Meldung löschen
    befehl("SZ_Alarm_Modus", "scharf")
    warte("SZ_Alarm_Modus", "scharf")
    melden("diele_tuerschloss/status/state", "blockiert")
    gewarnt = warte("SZ_Meldung", "Achtung: Haustür nicht verriegelt!")
    melden("diele_tuerschloss/status/state", "ok")
    befehl("SZ_Alarm_Modus", "aus")
    return gewarnt


def thermostat_faellt_aus():
    """Fehler: Das Thermostat meldet sich ab (wie ein Last Will)."""
    aktualisieren("SZ_Meldung", "-")
    melden("wohnzimmer_thermostat/status", "offline")
    gemeldet = warte("SZ_Meldung", "Thermostat Wohnzimmer nicht erreichbar")
    melden("wohnzimmer_thermostat/status", "online")
    zurueck = warte("SZ_Meldung", "Thermostat Wohnzimmer wieder erreichbar")
    return gemeldet and zurueck


def unbekannter_fensterwert():
    """Fehler: Der Fensterkontakt meldet ein Wort, das die MAP nicht kennt.

    Erwartung: openHAB behält den alten State (die Nachricht wird verworfen).
    """
    melden("wohnzimmer_fenster/zustand/state", "zu")
    warte("MQ_Wohnzimmer_Fenster_Kontakt", "CLOSED")
    melden("wohnzimmer_fenster/zustand/state", "gekippt")
    ergebnis = bleibt("MQ_Wohnzimmer_Fenster_Kontakt", "CLOSED")
    melden("wohnzimmer_fenster/zustand/state", "zu")
    return ergebnis


SZENARIEN = [
    licht_bei_dunkelheit,
    kein_licht_bei_helligkeit,
    fenster_senkt_heizung,
    scharf_mit_offenem_fenster,
    schloss_klemmt,
    thermostat_faellt_aus,
    unbekannter_fensterwert,
]

if __name__ == "__main__":
    fehler = 0
    for szenario in SZENARIEN:
        start = time.time()
        ok = szenario()
        fehler += not ok
        dauer = time.time() - start
        print(f"{'OK    ' if ok else 'FEHLER'} {szenario.__name__:28} "
              f"{dauer:4.1f} s", flush=True)
    client.loop_stop()
    bestanden = len(SZENARIEN) - fehler
    print(f"{bestanden} von {len(SZENARIEN)} Szenarien bestanden")
    sys.exit(1 if fehler else 0)
