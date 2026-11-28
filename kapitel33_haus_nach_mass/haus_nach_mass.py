"""Kapitel 33: Aus einer Hausbeschreibung (YAML) eine Simulation erzeugen.

python3 haus_nach_mass.py musterhaus.yaml erzeugen   Dateien für openHAB
python3 haus_nach_mass.py musterhaus.yaml starten    Geräte starten
"""

import argparse
import importlib
import os
import sys
import threading

import yaml

from geraetetypen import TYPEN

HIER = os.path.dirname(os.path.abspath(__file__))
GERAETE_REPO = os.environ.get(
    "VSH_GERAETE", os.path.join(HIER, "..", "Virtual-Smart-Home-MQTT-Devices")
)


def item_name(*teile):
    """("muster", "wz_licht", "power") -> Muster_Wz_Licht_Power"""
    woerter = "_".join(teile).replace("ü", "ue").replace("ä", "ae")
    return "_".join(w.capitalize() for w in woerter.split("_"))


def erzeugen(haus, ziel):
    p, broker = haus["praefix"], haus.get("broker", "localhost")
    port = haus.get("port", 1883)
    # Zugang für openHAB am Broker (optional, z. B. im Labor mit ACL)
    zugang = ""
    if haus.get("benutzer"):
        passwort = haus.get("passwort") or os.environ.get(
            haus.get("passwort_variable", ""), ""
        )
        zugang = (
            f',\n    username="{haus["benutzer"]}", password="{passwort}"'
        )

    things = [
        f"// erzeugt aus der Hausbeschreibung \"{haus['name']}\"",
        f'Bridge mqtt:broker:{p} "{haus["name"]} (Broker)" [',
        f'    host="{broker}", port={port}, clientID="openhab-{p}"{zugang}',
        "    ] {",
    ]
    items = [f'Group g{p.capitalize()} "{haus["name"]}" ["House"]']
    sitemap = [f'sitemap {p} label="{haus["name"]}" {{']
    for raum in haus["raeume"]:
        rg = "g" + item_name(p, raum["name"])
        items.append(
            f'Group {rg} "{raum["name"]}" (g{p.capitalize()})'
            f' ["{raum.get("tag", "Room")}"]'
        )
        sitemap.append(f'    Frame label="{raum["name"]}" {{')
        for g in raum["geraete"]:
            _, equip, kanaele = TYPEN[g["typ"]]
            gid, label = g["id"], g.get("label", g["id"])
            things += [
                f'    Thing topic {gid} "{label}" @ "{raum["name"]}" [',
                f'        availabilityTopic="{p}/{gid}/status",',
                '        payloadAvailable="online",'
                ' payloadNotAvailable="offline" ] {',
                "        Channels:",
            ]
            eg = item_name(p, gid)
            items.append(f'Group {eg} "{label}" ({rg}) ["{equip}"]')
            for kanal_daten in kanaele:
                kanal, ctyp, ityp, ilabel, zusatz, befehl, tags, symbol = (
                    kanal_daten
                )
                param = [f'stateTopic="{p}/{gid}/{kanal}/state"']
                if befehl:
                    param.append(f'commandTopic="{p}/{gid}/{kanal}/command"')
                if zusatz:
                    param.append(zusatz)
                kurz = ilabel.split(" [")[0]  # Label ohne Format
                things.append(f'            Type {ctyp} : {kanal} "{kurz}" [')
                things.append(
                    "                "
                    + ",\n                ".join(param)
                    + " ]"
                )
                name = item_name(p, gid, kanal)
                tagliste = ", ".join(f'"{t}"' for t in tags)
                # "Licht" am Gerät "Licht" nicht doppelt beschriften
                text = ilabel if kurz == label else f"{label} {ilabel}"
                items += [
                    f'{ityp} {name} "{text}" <{symbol}>',
                    f"    ({eg}) [{tagliste}]",
                    f'    {{ channel="mqtt:topic:{p}:{gid}:{kanal}" }}',
                ]
                # Aktoren bedienen, Sensoren nur anzeigen
                element = "Default" if befehl else "Text"
                sitemap.append(f"        {element} item={name}")
            things.append("    }")
        sitemap.append("    }")
    things.append("}")
    sitemap.append("}")
    os.makedirs(ziel, exist_ok=True)
    for endung, zeilen in (
        ("things", things),
        ("items", items),
        ("sitemap", sitemap),
    ):
        pfad = os.path.join(ziel, f"{p}.{endung}")
        with open(pfad, "w", encoding="utf-8") as f:
            f.write("\n".join(zeilen) + "\n")
        print(f"{pfad}: {len(zeilen)} Zeilen")


def starten(haus):
    os.environ["VSH_PRAEFIX"] = haus["praefix"]  # vor dem Import setzen!
    sys.path[:0] = [GERAETE_REPO, os.path.join(GERAETE_REPO, "geraete")]
    geraete = []
    for raum in haus["raeume"]:
        for g in raum["geraete"]:
            klasse = TYPEN[g["typ"]][0]
            modul = importlib.import_module(g["typ"])
            geraete.append(
                getattr(modul, klasse)(
                    geraet_id=g["id"],
                    broker=haus.get("broker", "localhost"),
                    port=haus.get("port", 1883),
                )
            )
    for geraet in geraete:  # wie haus.py: verbinden, dann Takt starten
        geraet.verbinden()
        threading.Thread(target=geraet._taktgeber, daemon=True).start()
    print(f"{len(geraete)} Geräte, Vorsilbe {haus['praefix']}", flush=True)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        for geraet in geraete:
            geraet.trennen()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("beschreibung")
    parser.add_argument("aktion", choices=["erzeugen", "starten"])
    parser.add_argument("--ziel", default="erzeugt")
    args = parser.parse_args()
    with open(args.beschreibung, encoding="utf-8") as f:
        haus = yaml.safe_load(f)
    if args.aktion == "erzeugen":
        erzeugen(haus, args.ziel)
    else:
        starten(haus)
