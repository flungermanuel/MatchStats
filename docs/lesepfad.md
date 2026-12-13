# Lesepfad: Der Weg eines Videos durch matchstats

Ziel: In ca. 1 bis 2 Stunden das Gerüst verstehen. Lies in dieser Reihenfolge. Beantworte jede Leitfrage **schriftlich in 1 bis 2 Sätzen**
(z. B. in `docs/lesepfad-antworten.md`), bevor du weiterliest; dann besprechen wir sie. Zeilennummern können sich nach Änderungen verschieben; suche dann nach dem Funktionsnamen.

Gesamtbild: **Befehl → Ablauf → Stufen → Dateien.** Jede Stufe liest ein Ergebnis oder erzeugt eins und legt es als Datei im Lauf-Ordner ab.

```
matchstats run clip.mp4 --out ergebnis\
   cli.py  ->  tracking_job.py (Ablauf)  ->  Erkennen -> Kamera -> Tracken -> Teams -> Darstellung
                                             |         |          |          |          |
                                       detections.json  camera.json tracks.json teams.json  Video
```

## Station 1: Der Befehl (`src/matchstats/cli.py`)
- `build_parser` (ab Zeile 31): welche Befehle gibt es? `_run_command` (ab Zeile 116): was prüft die Funktion, bevor sie etwas tut?
- Hinweis: `cli.py` enthält bewusst keine Rechenlogik, nur Argumente und Verdrahtung.
- **Leitfrage:** Welche Funktion macht die eigentliche Arbeit, und was passiert, wenn die Videodatei nicht existiert?

## Station 2: Der Ablauf (`src/matchstats/infrastructure/tracking_job.py`)
- `run_video_job` (ab Zeile 154), dann `_run_stages` (ab Zeile 181). Lies `_run_stages` von oben nach unten und nenne die Stufen in Reihenfolge.
- Achte auf: `detect_stage`, `camera_stage`, `track_stage`, `team_stage`, `render_tracks`.
- **Leitfragen:** (a) Was bedeutet `reused` bei der Erkennung, und warum ist das nützlich? (b) Was steht am Ende in `summary.json`?

## Station 3: Die Datentypen (`src/matchstats/domain/tracking.py`, 51 Zeilen)
- `FrameDetections`, `TrackPoint`, `Track`, `DetectionsDoc`. Das sind die "Sprache" zwischen den Stufen.
- **Leitfragen:** (a) Was ist der Unterschied zwischen `Detection` und `TrackPoint`? (b) Was bedeutet `visible=False`? (c) Warum ist `score` bei einem überbrückten Punkt `None` und nicht 0?

## Station 4: Eine Stufe und ihr Cache (`src/matchstats/application/tracking_stages.py`, ab Zeile 49)
- `_stage_params`, `_is_reusable`, `detect_stage` (ab Zeile 74): erst prüfen, ob es das Ergebnis schon gibt, sonst rechnen, dann speichern.
- **Leitfragen:** (a) Wann wird die Erkennung nicht neu berechnet? (b) Was passiert, wenn du `detect_every` änderst? (c) Wo wird gespeichert, und warum weiß diese Datei nichts von Dateien (Stichwort `StageStore`)?

## Station 5: Austauschbarkeit (`application/detector.py`, `infrastructure/rfdetr_detector.py`, `tracking_job.py` Zeilen 74 bis 98)
- `Detector` ist eine Schnittstelle (Port): "Bild rein, Boxen raus". `RfDetrDetector` ist eine Umsetzung. `build_detector` entscheidet, welche benutzt wird.
- **Leitfragen:** (a) Was müsstest du tun, um einen anderen Detektor einzubauen? (b) Warum importiert `build_detector` `rfdetr` erst innerhalb der Funktion? (c) Was sagt `tests/test_architecture.py` über Importe?

## Station 6: Der Tracker (`src/matchstats/application/tracker.py`, Funktion `track` ab Zeile 87)
- Lies die Schleife über die Bilder: hohe Scores zuerst (`_associate`), niedrige danach, neue Kandidaten aus freien hohen Scores, Spuren warten (`_keeps_waiting`).
- **Leitfragen:** (a) Wie entsteht eine neue ID, und wann erst? (Suche `track_min_hits`.) (b) Was passiert mit einer Spur, die in diesem Bild nicht zugeordnet wurde? (c) Wo kommt die Kamerabewegung ins Spiel?

## Station 7: Tests als Anforderungen (`tests/test_tracker_rules.py`)
- Lies nur die **Funktionsnamen** der Tests, dann einen davon vollständig.
- **Leitfrage:** Suche einen Test aus und beschreibe in eigenen Worten, was er verlangt. Stimmt der Code in `tracker.py` damit überein? Finde die Stelle.

## Station 8: Selbst ausprobieren (Vorhersage, dann Lauf)
1. Sage vorher: Was passiert, wenn du `detect_every` von 5 auf 25 setzt (weniger Erkennungen)? Wird das Ergebnis schneller, besser oder schlechter, und warum?
2. Setze den Wert in einer eigenen Konfigurationsdatei (`--config`, siehe `src/matchstats/infrastructure/default.toml`) und lass einen kurzen Lauf mit einer neuen Ausgabemappe laufen.
3. Vergleiche mit deiner Vorhersage. Wir besprechen die Abweichung.

## Bonus: Fehler finden
Wenn du fertig bist, baue ich in eine **Kopie** einer Funktion einen kleinen Fehler ein. Du findest ihn per Lesen, ohne den Code auszuführen.
