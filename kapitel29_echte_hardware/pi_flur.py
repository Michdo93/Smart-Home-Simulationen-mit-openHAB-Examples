"""Kapitel 29: dieselben Topics mit echter Hardware am Raspberry Pi.

Ein Taster an GPIO 17 meldet sich wie ein simulierter Sensor, eine LED an
GPIO 27 verhält sich wie die simulierte Lampe. openHAB merkt keinen
Unterschied zu den Geräten aus Teil IV.

    python3 pi_flur.py          echte Pins (Raspberry Pi mit gpiozero)
    python3 pi_flur.py --mock   Pins nur simuliert, Taster drückt sich selbst
"""

import argparse
import os
import sys
import threading
import time

from gpiozero import LED, Button, Device

HIER = os.path.dirname(os.path.abspath(__file__))
VSH = os.path.join(HIER, "..", "Virtual-Smart-Home-MQTT-Devices")
sys.path.insert(0, VSH)
from vsh import Aktor, Sensor  # noqa: E402


class Taster(Sensor):
    """Taster an GPIO 17: ON beim Drücken, OFF beim Loslassen."""

    standard_id = "pi_flur_taster"
    kanaele = {"taster": "OFF"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.knopf = Button(17)
        self.knopf.when_pressed = lambda: self.melden("taster", "ON")
        self.knopf.when_released = lambda: self.melden("taster", "OFF")


class Lampe(Aktor):
    """LED an GPIO 27, schaltet auf Befehl und meldet danach ihren State."""

    standard_id = "pi_flur_lampe"
    kanaele = {"power": "OFF"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.led = LED(27)

    def befehl(self, kanal, text):
        if kanal != "power" or text not in ("ON", "OFF"):
            return
        if text == "ON":
            self.led.on()
        else:
            self.led.off()
        # den State aus der Hardware lesen, nicht aus dem Befehl
        self.melden("power", "ON" if self.led.is_lit else "OFF")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--broker", default=os.environ.get("MQTT_BROKER",
                                                           "localhost"))
    parser.add_argument("--mock", action="store_true")
    args = parser.parse_args()
    if args.mock:
        from gpiozero.pins.mock import MockFactory
        Device.pin_factory = MockFactory()

    geraete = [Taster(broker=args.broker), Lampe(broker=args.broker)]
    for geraet in geraete:
        geraet.verbinden()
    print("Taster an GPIO 17, LED an GPIO 27. Ende mit Strg+C.", flush=True)

    if args.mock:
        def druecken():  # alle 10 Sekunden einmal kurz drücken
            pin = Device.pin_factory.pin(17)
            while True:
                time.sleep(10)
                pin.drive_low()   # gedrückt (Taster gegen Masse)
                time.sleep(0.5)
                pin.drive_high()
        threading.Thread(target=druecken, daemon=True).start()

    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        for geraet in geraete:
            geraet.trennen()


if __name__ == "__main__":
    main()
