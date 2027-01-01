# FS25 ModHub Crossplay – RSS-Feed

[![ModHub-Feed](https://github.com/ForlornWongraven/CheckModHub/actions/workflows/modhub.yml/badge.svg?branch=main)](https://github.com/ForlornWongraven/CheckModHub/actions/workflows/modhub.yml)
![Letzter Lauf](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/ForlornWongraven/CheckModHub/main/badge.json&v=2)

Der Farming Simulator ModHub bietet (soweit bekannt) keinen eigenen RSS-Feed. Dieses Projekt erzeugt einen für die Sektion **Crossplay** des FS25.

**Feed abonnieren:** <https://forlornwongraven.github.io/CheckModHub/feed.xml>

## Funktionsweise

1. `modhub_feed.py` liest die ersten drei Seiten der Crossplay-Liste.
2. Neu aufgetauchte Mods werden mit Titel, Autor und Link zur Mod-Seite in `feed.xml` eingetragen (maximal 200 Einträge).
3. Der Workflow committet die Änderungen, GitHub Pages liefert den Feed aus.

## Zeitplan

Neue Mods erscheinen in der Regel werktags zwischen 16 und 19 Uhr (deutsche Zeit). Da GitHub geplante Läufe verspäten oder auslassen kann, gibt es von 10 bis 18 Uhr mehrere Startversuche:

- Starts vor 13:30 Uhr beenden sich sofort.
- Ein späterer Start wartet bis 16 Uhr und fragt dann bis etwa 19:10 Uhr alle 15 Minuten ab.
- Über **Actions → ModHub-Feed → Run workflow** lässt sich eine einzelne Abfrage auslösen. Während eines langen Laufs wartet sie, bis dieser beendet ist.

## Dateien

| Datei | Inhalt |
|---|---|
| `modhub_feed.py` | Liest die Liste und erzeugt den Feed |
| `.github/workflows/modhub.yml` | Zeitplan und Ablauf |
| `feed.xml` | Der RSS-Feed |
| `state.json` | Zuletzt gesehene Mods und Feed-Einträge |
| `badge.json` | Zeitpunkt für das Badge „Letzter Lauf“ |
| `tests/` | Tests für das Skript |

## Lokal testen

Benötigt nur Python 3, keine zusätzlichen Pakete.

```bash
python3 -m unittest discover tests
python3 modhub_feed.py   # ruft den ModHub ab und ändert feed.xml und state.json
```

## Grenzen

- Updates eines Mods werden nur gemeldet, wenn er vorher von den ersten drei Seiten verschwunden war.
- Ändert der ModHub seinen Seitenaufbau, findet das Skript eventuell nichts mehr.

## Hinweis

Privates Projekt ohne Verbindung zu GIANTS Software. Alle Mods und Inhalte gehören ihren jeweiligen Urhebern.
