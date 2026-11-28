# Kapitel 34: Rauchalarm in Python (Python Scripting, GraalPy)
from datetime import datetime

from openhab import rule, Registry
from openhab.triggers import ItemStateChangeTrigger


@rule(triggers=[ItemStateChangeTrigger("MQ_Kueche_Rauchalarm", "ON")])
class RauchalarmPython:
    def execute(self, module, input):
        Registry.getItem("MQ_Diele_Licht").sendCommand("ON")
        zeit = datetime.now().strftime("%H:%M:%S")
        Registry.getItem("RS_Meldung_Python").postUpdate(
            "Rauchalarm um " + zeit
        )
