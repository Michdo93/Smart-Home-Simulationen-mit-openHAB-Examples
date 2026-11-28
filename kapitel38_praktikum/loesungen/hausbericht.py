"""Übung 3 (Musterlösung): Welche Lichter sind an, welche Fenster offen?

python3 hausbericht.py gruppe1
"""

import os
import sys

from openhab import Items, OpenHABClient

gruppe = sys.argv[1]
client = OpenHABClient(
    os.environ.get("OPENHAB_URL", "http://localhost:8090"),
    token=os.environ.get("OPENHAB_TOKEN"),
)
alle = Items(client).getItems(fields="name,label,state,tags,groupNames")
label = {i["name"]: i.get("label", i["name"]) for i in alle}
for item in alle:
    if not item["name"].startswith(gruppe.capitalize() + "_"):
        continue
    gruppen = item["groupNames"] or [item["name"]]  # Items ohne Gruppe
    geraet = label.get(gruppen[0], item["name"])
    if "Light" in item["tags"] and item["state"] not in ("OFF", "0", "NULL"):
        print(f"an: {geraet}")
    if "OpenState" in item["tags"] and item["state"] == "OPEN":
        print(f"offen: {geraet}")
