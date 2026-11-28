# Kapitel 34: Rauchalarm als HABApp-Regel (läuft außerhalb von openHAB)
from datetime import datetime

import HABApp
from HABApp.core.events import ValueChangeEventFilter
from HABApp.openhab.items import StringItem, SwitchItem


class Rauchalarm(HABApp.Rule):
    def __init__(self):
        super().__init__()
        self.licht = SwitchItem.get_item("MQ_Diele_Licht")
        self.meldung = StringItem.get_item("RS_Meldung_HABApp")
        alarm = SwitchItem.get_item("MQ_Kueche_Rauchalarm")
        alarm.listen_event(self.bei_alarm, ValueChangeEventFilter(value="ON"))

    def bei_alarm(self, event):
        self.licht.on()
        zeit = datetime.now().strftime("%H:%M:%S")
        self.meldung.oh_post_update("Rauchalarm um " + zeit)


Rauchalarm()
