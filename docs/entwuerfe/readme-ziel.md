# README-Zielbild (Entwurf, nur Gerüst)

Dies ist die Skizze, wie die README am Ende aussehen soll. Alles in `[...]` ist **Platzhalter**: Zahlen, Bilder und Befehle werden erst eingetragen, wenn sie gemessen oder gebaut sind. Nichts hier ist ein Ergebnis.
Die heutige `README.md` bleibt unverändert, bis die Teile existieren.

---

# matchstats

Aus einem Fußballvideo wird ein annotiertes Video (Spieler, feste IDs, Teams) und eine Draufsicht mit Heatmap.
Portfolio-Projekt: Bildverarbeitung auf der CPU, saubere Schichtenarchitektur, Tests, Docker, CI.

[Badge: CI grün]  [Badge: Python 3.13]  [Badge: Lizenz]

## Ergebnis auf einen Blick
[Demo-GIF: annotiertes Video, 10 Sekunden]  [Bild: Minimap]  [Bild: Heatmap eines Spielers]

| Was | Wert | Quelle |
|---|---|---|
| Erkennung (Recall, Precision, gesamt / nah / fern) | [aus T7-Bericht] | 60 beschriftete Bilder, ein Spiel |
| ID-Wechsel pro Minute (Handzählung, 6 bis 8 Spieler) | [aus T7-Bericht, falls gezählt] | clip1 |
| Teamzuordnung (Anteil richtig) | [aus T7-Bericht] | Testset |
| Rechenzeit je Videominute | [gemessen] | Laptop, nur CPU |

Die Zahlen gelten für **ein Spiel und eine Perspektive**. Mehr dazu unter "Grenzen".

## Ausprobieren (2 Minuten)
```
[docker compose up   oder   matchstats run clip.mp4 --out ergebnis/]
```
Ergebnis: [Dateiliste: tracks.mp4, minimap.mp4, heatmap.png, report.md]
Selbsttest mit Erwartungswerten: [docs/demo.md]

## Wie es funktioniert
[Architekturbild: Befehl → Ablauf → Erkennen → Kamera → Tracken → Teams → Darstellung/Draufsicht]
- **Erkennung:** vortrainiertes Netz RF-DETR (Apache 2.0) hinter einer austauschbaren Schnittstelle; optional Kacheln für ferne Spieler.
- **Tracking:** ByteTrack-ähnlich, eigene Umsetzung, mit Kamerabewegungs-Ausgleich.
- **Teams:** Trikotfarben, Abstimmung je Spur.
- **Draufsicht:** manuelle Kalibrierung (Punkte auf einem Schlüsselbild) und Umrechnung in Meter.
- Jede Stufe speichert ihr Ergebnis als Datei; spätere Läufe nutzen den Cache.
Details: [docs/architektur.md], Entscheidungen: [docs/entscheidungen/].

## Qualität
- [Anzahl] Tests, Schichten werden automatisch geprüft (`tests/test_architecture.py`).
- CI: Tests und Linting bei jedem Push.
- Entscheidungsnotizen mit Alternativen und Lizenzüberlegung (RF-DETR statt AGPL-Detektor).

## Grenzen (offen benannt)
- Messung aus **einem** Spiel; andere Winkel sind ungemessen.
- Teamzuordnung nicht fehlerfrei: [Anteil gemischter Spuren aus Bericht].
- Kalibrierung manuell und je Clip; bei starkem Schwenk/Zoom nur abschnittsweise gültig [falls zutreffend].
- Kein Ball, keine taktischen Kennzahlen über die Heatmap hinaus.

## Ausblick
Kleine API mit Hintergrund-Worker, zweites Spiel mit anderem Winkel, Fine-Tuning des Detektors, Ball, weitere Kennzahlen.

## Einrichten
[Kurzfassung aus der heutigen README: Python 3.13, ffmpeg, pip install ...]

## Daten und Datenschutz
Rohvideos, Bilder und Ergebnisse bleiben lokal und liegen nicht im Git. Keine Spielernamen.

---

## Was noch fehlt, bis dieses Gerüst gefüllt werden kann
- T7: Bericht und Zahlen.
- Draufsicht, Minimap, Heatmap (Kalibrierung).
- Docker und CI.
- Demo-GIF (aus dem annotierten Video, ohne erkennbare Personen? **Datenschutz klären**: Bilder von Spielern im Demo nur mit Einwilligung, sonst verpixeln oder nur Draufsicht zeigen).
