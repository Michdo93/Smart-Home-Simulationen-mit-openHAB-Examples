"""Kapitel 35: Welche simulierten Geräte gibt es, und sind sie erreichbar?"""

from openhab import Items, Things

from verbindung import verbinden

client = verbinden()

# Things des MQTT-Hauses: eines je simuliertem Gerät
geraete = [
    t
    for t in Things(client).getThings(summary=True)
    if t["UID"].startswith("mqtt:topic:vsh:")
]
print(f"{len(geraete)} simulierte Geräte:")
for t in sorted(geraete, key=lambda t: t["UID"]):
    status = t["statusInfo"]["status"]
    print(f"  {t['UID'].split(':')[-1]:<24} {status}")

# Items des MQTT-Hauses mit ihrem Zustand
items = Items(client).getItems(fields="name,type,state")
mq = [
    i for i in items if i["name"].startswith("MQ_") and i["type"] != "Group"
]
print(
    f"\n{len(mq)} Items, davon NULL: "
    f"{sum(1 for i in mq if i['state'] == 'NULL')}"
)
for name in (
    "MQ_Wohnzimmer_Temperatur",
    "MQ_Diele_Licht",
    "MQ_Wohnzimmer_Rollladen_Position",
):
    zustand = next(i["state"] for i in mq if i["name"] == name)
    print(f"  {name:<34} {zustand}")
