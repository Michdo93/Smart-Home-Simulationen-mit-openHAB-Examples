# Smart Home Simulationen mit openHAB – Beispiele

Begleit-Repository zum Buch *Smart Home Simulationen mit openHAB – Geräte,
Häuser und ganze Labore simulieren, für Entwicklung, Lehre und
Kundenprojekte, ganz ohne Hardware*. Alle Konfigurationen sind Textdateien;
getestet mit openHAB 5.2.3, Mosquitto 2.0.18 und Python 3.13.

## Klonen

Die vier Simulations-Repositorys sind als Submodule eingebunden:

```bash
git clone --recurse-submodules https://github.com/Michdo93/Smart-Home-Simulationen-mit-openHAB-Examples.git
```

| Submodul | Inhalt | Teil |
|---|---|---|
| [openhab_static_examples](https://github.com/Michdo93/openhab_static_examples) | ein ungebundenes Item je Typ mit Regeln und Sitemap | II |
| [openHAB-Virtual-Smart-Home](https://github.com/Michdo93/openHAB-Virtual-Smart-Home) | ein virtuelles Haus aus Items und Regeln | III |
| [Virtual-Smart-Home-MQTT-Devices](https://github.com/Michdo93/Virtual-Smart-Home-MQTT-Devices) | 14 simulierte Geräte in Python über MQTT | IV |
| [openHAB-Virtual-Smart-Home-MQTT-Devices](https://github.com/Michdo93/openHAB-Virtual-Smart-Home-MQTT-Devices) | die passende openHAB-Konfiguration | IV |

## Beispiele der Kapitel

| Ordner | Inhalt |
|---|---|
| `kapitel04_state_command` | zwei Lampen mit und ohne autoupdate |
| `kapitel06_itemtypen` | Mengen mit Einheit, Call-Item, Gruppe mit Funktion |
| `kapitel07_sitemaps` | Sitemap als Bedienfeld, simulierter Fensterkontakt |
| `kapitel08_rules_dsl` | Sensor, Rollladen mit Laufzeit, Licht mit Nachlauf, Fenstergruppe |
| `kapitel09_design_patterns` | Expire, Wächter, Proxy-Item, Bedienelemente |
| `kapitel15_persistence` | Verläufe auswerten und als Diagramm zeigen |
| `kapitel24_licht_heizung` | Licht bei Bewegung, Fenster und Heizung (MQTT-Geräte) |
| `kapitel25_anwesenheit` | Anwesenheitssimulation mit Zeitraffer |
| `kapitel26_alarm_energie` | Alarmanlage, Lastabwurf, Waschmaschine fertig |
| `kapitel27_szenarien` | Prüfprogramm für Szenarien, Reaktion auf Geräteausfall |
| `kapitel28_eigenes_geraet` | eigenes Gerät: Garagentor mit Lichtschranke |
| `kapitel29_echte_hardware` | Raspberry Pi mit gpiozero, ESP32 mit MicroPython |
| `kapitel30_vorfuehrung` | Regeln und Drehbuch für eine Vorführung beim Kunden |
| `kapitel32_geraet_nachbilden` | Nachbau einer Steckdose mit Tasmota-Firmware |
| `kapitel33_haus_nach_mass` | Hausbeschreibung (YAML) und Generator für Things, Items, Sitemap |
| `kapitel34_regelsprachen` | eine Regel in Rules DSL, JavaScript, Python, Groovy, HABApp, Node-RED |
| `kapitel35_rest` | Programme über die REST API mit `python-openhab-rest-client` |
| `kapitel36_testsuite` | das Haus mit `openhab-test-suite` und pytest prüfen |
| `kapitel37_labor` | Labor für Kurse: ein Haus je Gruppe, Broker-Konten, ACL, Zurücksetzen |
| `kapitel38_praktikum` | Beispielpraktikum: Aufgaben, Musterlösungen, automatische Bewertung |

## Installation

Die Dateien gehören in die gleichnamigen Ordner von `conf` (bei
Paketinstallationen `/etc/openhab`): `*.items` nach `items/`, `*.rules` nach
`rules/`, `*.sitemap` nach `sitemaps/`, `*.things` nach `things/`. Things und
Items zuerst kopieren, die Regeln ein paar Sekunden später – sonst lädt
openHAB Regeln, deren Items es noch nicht kennt.

Kapitel 7 nutzt `transform/de.map` aus `openhab_static_examples`, die Kapitel
ab 24 die MQTT-Geräte und ihre openHAB-Konfiguration aus Teil IV.

Für die Python-Programme:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Das Prüfprogramm in Kapitel 27 liest den Zugang aus Umgebungsvariablen:

```bash
export OPENHAB_URL=http://localhost:8090
export OPENHAB_TOKEN=<API-Token aus der Main UI>
python3 kapitel27_szenarien/szenarien.py
```

Hinweise:

- Das ESP32-Programm in Kapitel 29 ist nicht auf Hardware getestet.
- Der Tasmota-Nachbau in Kapitel 32 folgt der Tasmota-Dokumentation und
  wurde nicht mit einem echten Gerät verglichen.
- `kapitel37_labor/docker-compose.yml` ist eine ungetestete Vorlage.
- `labor_einrichten.py` schreibt Passwörter nach `labor/` – dieser Ordner ist
  in `.gitignore` eingetragen und gehört nie in ein Repository.
- Die HABApp-Konfiguration enthält den Platzhalter `<token>`; das echte Token
  nur lokal eintragen.

## Unterstützen

Wenn Ihnen dieses Projekt hilft, freue ich mich über einen Kaffee:

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/Michdo93)

## Lizenz

MIT – siehe [LICENSE](LICENSE).
