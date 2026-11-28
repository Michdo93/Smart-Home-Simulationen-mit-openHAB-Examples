"""Kapitel 33: Bauplan je Gerätetyp -- Simulator-Klasse, Channels, Items.

Jeder Kanal: (kanal, channel-typ, item-typ, label, zusatz, befehl, tags,
symbol)
"""

TYPEN = {
    "lampe": ("Lampe", "Lightbulb", [
        ("power", "switch", "Switch", "Licht", "", True,
         ["Switch", "Light"], "light"),
    ]),
    "dimmer": ("Dimmer", "Lightbulb", [
        ("helligkeit", "dimmer", "Dimmer", "Helligkeit [%d %%]",
         "min=0, max=100, step=10", True, ["Control", "Light"], "slider"),
    ]),
    "rollladen": ("Rollladen", "Blinds", [
        ("position", "rollershutter", "Rollershutter", "Position [%d %%]",
         'on="UP", off="DOWN", stop="STOP"', True,
         ["Control", "OpenLevel"], "rollershutter"),
    ]),
    "steckdose": ("Steckdose", "PowerOutlet", [
        ("power", "switch", "Switch", "Schalter", "", True,
         ["Switch", "Power"], "poweroutlet"),
        ("leistung", "number", "Number:Power", "Leistung [%.1f W]",
         'unit="W"', False, ["Measurement", "Power"], "energy"),
    ]),
    "temperatursensor": ("Temperatursensor", "Sensor", [
        ("temperatur", "number", "Number:Temperature",
         "Temperatur [%.1f °C]", 'unit="°C"', False,
         ["Measurement", "Temperature"], "temperature"),
        ("feuchte", "number", "Number:Dimensionless", "Feuchte [%d %%]",
         'unit="%"', False, ["Measurement", "Humidity"], "humidity"),
    ]),
    "fensterkontakt": ("Fensterkontakt", "Window", [
        ("zustand", "contact", "Contact", "Fenster [%s]",
         'transformationPattern="MAP:vsh_fenster.map"', False,
         ["OpenState"], "window"),
    ]),
    "bewegungsmelder": ("Bewegungsmelder", "MotionDetector", [
        ("bewegung", "switch", "Switch", "Bewegung [%s]", "", False,
         ["Status", "Presence"], "motion"),
    ]),
    "rauchmelder": ("Rauchmelder", "SmokeDetector", [
        ("alarm", "switch", "Switch", "Rauchalarm [%s]", "", False,
         ["Alarm", "Smoke"], "siren"),
    ]),
}  # fmt: skip
