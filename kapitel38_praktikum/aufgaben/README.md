# Praktikum Smart Home – Übungsblatt

Jede Gruppe hat ein eigenes simuliertes Haus (Wohnung Muster). Alle Items
beginnen mit der Vorsilbe der Gruppe, z. B. `Gruppe1_`. Die Geräte melden
sich am Labor-Broker mit dem Konto der Gruppe an.

| Übung | Thema | Abgabe | Punkte |
|---|---|---|---|
| 1 | Bewegung und Licht (Rules DSL) | `u1.rules` | 2 |
| 2 | Rauchalarm (Regelsprache frei) | `u2.*` | 2 |
| 3 | Hausbericht über die REST API (Python) | `hausbericht.py` | 2 |
| 4 | Kaffeewächter mit Ereignissen (Python) | `kaffeewaechter.py` | 2 |
| 5 | Ein eigenes Gerät: der Briefkasten | `briefkasten/` | 2 |

## Übung 1 – Bewegung und Licht
Meldet `<Gruppe>_Flur_Bewegung_Bewegung` eine Bewegung, geht
`<Gruppe>_Flur_Licht_Power` an. Endet die Bewegung, geht das Licht
10 Sekunden später aus – es sei denn, vorher kommt eine neue Bewegung.

## Übung 2 – Rauchalarm
Wechselt `<Gruppe>_Kue_Rauch_Alarm` auf `ON`, gehen Deckenlicht und
Flurlicht an, die Stehlampe auf 100 % und der Rollladen fährt ganz hoch.

## Übung 3 – Hausbericht
`python3 hausbericht.py <gruppe>` gibt je eingeschaltetem Licht eine Zeile
`an: <Gerät>` und je offenem Fenster eine Zeile `offen: <Gerät>` aus.
`<Gerät>` ist das Label des Geräts (der Equipment-Gruppe), z. B.
`an: Deckenlicht`. Adresse und Token kommen aus `OPENHAB_URL` und
`OPENHAB_TOKEN`.

## Übung 4 – Kaffeewächter
`python3 kaffeewaechter.py <gruppe>` läuft dauerhaft. Ist die
Kaffeemaschine (`<Gruppe>_Kue_Kaffee_Power`) 15 Sekunden lang
eingeschaltet, schaltet das Programm sie aus. Verwenden Sie den
Ereignisstrom (SSE), kein regelmäßiges Abfragen.

## Übung 5 – Briefkasten
Schreiben Sie ein simuliertes Gerät `briefkasten` mit den Kanälen `post`
(`ja`/`nein`) und `klappe` (`auf`/`zu`) und binden Sie es in openHAB ein:
Thing `mqtt:topic:<gruppe>:briefkasten`, Items `<Gruppe>_Briefkasten_Post`
(Switch) und `<Gruppe>_Briefkasten_Klappe` (Contact).

## Bewertung
Die Abgaben werden automatisch mit `pruefung/bewertung.py` geprüft. Jede
Übung zählt 2 Punkte, wenn alle ihre Tests bestehen.
