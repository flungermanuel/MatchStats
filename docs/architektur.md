# matchstats: Systemkarte

Stand: 2026-12-24, mit dem Code abgeglichen (Dateinamen, Module, Dateiversionen); Code unverändert seit T6 (`matchstats run`: Ausgabe eines einzelnen Videos ohne Bibliothek, gleicher Ablauf wie `track`); davor T5b2 (Teams im Lauf `matchstats track`, Teamfarben in der Darstellung); davor T5c2b (Rasen-Filter je Spur); T5c2a (Farbmerkmal K3); T5c1 (Abstimmungs-Mindesthöhe, Standard aus); T5b1 Teams je Spur mit `teams.json`; T5a Teamzuordnung als Messung, T4b. Drei Teile:
- **Kurzfassung**: das Wichtigste auf einer Seite, zum Einstieg.
- **Teil A: Zielbild** (abgeleitet aus `docs/workflow-spielanalyse.md`): wie das fertige System aufgebaut ist. Ein **Entwurf zur Bestätigung**, keine Spezifikation. Er ändert weder die Schichten aus CLAUDE.md noch die Woche-1-Spezifikation.
- **Teil B: Stand heute**: was im Repo existiert. Was nicht als *(geplant)* markiert ist, existiert. **unklar** = im Repo nicht gefunden oder nicht entschieden.

# Kurzfassung

**In einem Satz:** Ein Video läuft durch mehrere Stufen; jede Stufe legt ihr Ergebnis als Datei ab, und die nächste arbeitet damit weiter.

```mermaid
flowchart LR
    CLI["cli.py<br/>Befehl lesen"] --> JOB["tracking_job.py<br/>Stufen verdrahten"]
    JOB --> E["Erkennung<br/>detections.json"]
    E --> K["Kamera<br/>camera.json"]
    K --> T["Spuren<br/>tracks.json"]
    T --> M["Teams<br/>teams.json"]
    M --> R["Darstellung<br/>tracks.mp4"]
    R --> S["Kennzahlen<br/>summary.json"]
```

Die Pfeile zeigen die Reihenfolge, nicht jede Datei, die eine Stufe liest. Das genaue Bild steht in `docs/diagramme.md`, Abschnitt 3.

| Schicht | Alltagsbild (Restaurant) | Aufgabe |
|---|---|---|
| `cli` | Kellner | Befehl lesen, Ergebnis melden |
| `infrastructure` | Geräte und Lieferanten | Video, Dateien, KI-Modell, Verdrahtung |
| `application` | Rezept | Stufen und Schnittstellen (Ports) |
| `domain` | Grundbegriffe | Datentypen und Regeln |

Jede Schicht darf nur weiter innen liegende benutzen (`cli` -> `infrastructure` -> `application` -> `domain`). `tests/test_architecture.py` prüft das.

## Tech-Stack

Lizenzen laut Metadaten der installierten Pakete (24.12.2026), außer wo anders angegeben. "Nicht dokumentiert" heißt: Im Repo steht keine Begründung.

| Baustein | Wofür | Warum | Alternative | Lizenz | Beleg |
|---|---|---|---|---|---|
| Python (mindestens 3.12) | Sprache | nicht dokumentiert | nicht dokumentiert | PSF (nicht im Repo belegt) | `pyproject.toml` |
| RF-DETR (mit PyTorch, CPU) | Personen erkennen | freie Lizenz, in der Messung besser bei fernen Spielern | YOLO: schneller, aber AGPL und schwächer bei fernen Spielern | Apache 2.0; PyTorch: mehrere freie Lizenzen | Notiz 0004 |
| YOLO (ultralytics) | nur Vergleich, optional | Vergleichswert | siehe RF-DETR | **AGPL-3.0** | Notiz 0004 |
| Eigener Tracker (NumPy, SciPy) | Boxen zu Spuren verbinden | überschaubar, mit künstlichen Daten testbar | ultralytics, boxmot (verworfen) | eigener Code; SciPy: BSD | Notiz 0006 |
| OpenCV | Video lesen und schreiben, Kamerabewegung | nicht dokumentiert | nicht dokumentiert | Apache 2.0 | `pyproject.toml`, Notiz 0008 |
| NumPy | Rechnen, Teamfarben | keine neue Abhängigkeit, deterministisch | Embedding-Modell (zurückgestellt) | BSD-3-Clause und weitere freie | Notiz 0009 |
| Pillow | Bilder | nicht dokumentiert | nicht dokumentiert | MIT-CMU | `pyproject.toml` |
| JSON-Dateien | Ergebnisse speichern | jede Stufe einzeln wiederholbar | Datenbank | keine | Notizen 0005, 0006 |
| Label Studio (eigene Umgebung) | Testbilder beschriften | lokal, ohne Docker | siehe Notiz | Apache 2.0 (laut Notiz) | Notiz 0003 |
| pytest, ruff | Tests, Stilprüfung | nicht dokumentiert | nicht dokumentiert | MIT | `pyproject.toml` |

# Teil A: Zielbild

## A1. Fachliche Bausteine (Begriffe des Workflows)

```
Spiel (Match)
 └─ Clip  (Video einer Halbzeit/eines Abschnitts + Aufnahme-Profil)
     └─ Lauf (Run)  = ein Verarbeitungsdurchgang mit festen Parametern
         ├─ Erkennungen  → Spuren → Teams
         ├─ Kalibrierung → Feldspuren (Positionen in Metern)
         ├─ Kennzahlen → Bericht
         └─ Korrekturen (getrennt von den Rohdaten)
```
- **Rohdaten sind unveränderlich.** Jede Stufe schreibt eine neue Datei; Korrekturen des Anwenders liegen in einer eigenen Datei und werden beim Lesen darübergelegt.
- **Alles ist abgeleitet:** Ändert sich ein Parameter, entsteht ein neuer Lauf. Neue Kennzahlen brauchen nur die letzte Stufe (Leitprinzip Daten → Erkenntnisse → Darstellung).
- **Messung = Wert + Sichtbarkeit + Unsicherheit.** Unbekannt ist `null`, nie 0.

## A2. Pipeline-Stufen (je Clip und Lauf)

Jede Stufe liest nur Dateien der Vorstufen und schreibt genau ihre eigenen. Bildverarbeitung steckt nur in den Stufen 1 bis 4 (Modelle); ab Stufe 5 wird nur gerechnet.

| Nr | Stufe | Eingabe | Ausgabe | Austauschbar über Port | Stand |
|---|---|---|---|---|---|
| 0 | Import und Aufbereitung | Rohvideo | `clip.mp4`, `clip.json` | `Library`, später `VideoPreparer` (Deinterlacen) | Import da, Deinterlacen manuell |
| 1 | Aufnahmeprüfung: Abschnitte, Kamerabewegung | Video | `segments.json`, `camera.json` | `SegmentClassifier`, `CameraMotionEstimator` | Kamerabewegung **vorhanden** (T4b, `camera.json`); Abschnitte **geplant** |
| 2 | Erkennung | Video (jedes N-te Bild) | `detections.json` | `Detector` (RF-DETR, YOLO) | **vorhanden** |
| 3 | Spurbildung | `detections.json` (+ `camera.json`) | `tracks.json` | `Tracker` | **vorhanden** (T4) |
| 4 | Teamzuordnung und Rollen | Video-Ausschnitte der Spuren, `tracks.json` | `teams.json` (Team, Torhüter, Schiedsrichter, Unsicherheit, Rasen-Filter) | `TeamClassifier`, `GroundCheck` | **Im `track`-Lauf** (T5b2: läuft immer, auch mit `--no-render`); Stufe `team_stage` mit Cache (T5b1); Farbverfahren mit Merkmal K3 (T5c2a) und Rasen-Filter je Spur (T5c2b); Messung über `evaluate-teams` |
| 5 | Kalibrierung und Projektion | Schlüsselbilder (manuell), `tracks.json` | `calibration.json`, `pitch_tracks.json` | `Calibrator` | geplant (Woche 2) |
| 6 | Qualitätsprüfung | alle Vorstufen | `quality.json` | `QualityCheck` (Regeln) | geplant |
| 7 | Kennzahlen | `pitch_tracks.json`, `teams.json`, `corrections.json` | `metrics.json` | `Metric` (eine Klasse je Kennzahl) | geplant |
| 8 | Darstellung und Bericht | Kennzahlen, Spuren | Heatmap-PNG, Minimap-Video, `report.md` | `Renderer` | Spuren-Video da (`render/`, seit T5b2 in Teamfarbe), Rest geplant (T6, T7) |

Stufen 1 bis 3 wirken auf das Video, Stufe 7 und 8 **nie** (nur auf Daten). Das ist die Garantie, dass neue Kennzahlen keinen Bildlauf brauchen.

**Stufenkette und Cache:** Jede Stufe hat `stage_params` (ihre Parameter), und die Dateien der Vorstufen. Passt beides zur gespeicherten Datei, wird die Stufe übersprungen. Heute gilt das für Erkennung und Kamerabewegung (Abschnitt 3); die Verallgemeinerung kommt erst, wenn die zweite teure Stufe (Kalibrierung oder Teams) existiert (Bremse: nicht vorher bauen).

## A3. Anwendungsfälle und Einstiegspunkte

Die Fachlogik liegt als **Anwendungsfälle** in `application/`. Jede Oberfläche ruft dieselben auf:

| Anwendungsfall (Workflow-Schritt) | Heute | Später |
|---|---|---|
| Spiel anlegen / Clip importieren (1, 2) | CLI `match add`, `clip import` | Upload in der Weboberfläche |
| Verarbeitung starten (5) | CLI `track` | API-Aufruf, Auftrag in Warteschlange, Worker führt Stufen aus |
| Kalibrieren (4) | | Kalibrierwerkzeug (Bild anklicken) |
| Korrigieren (7) | | Viewer schreibt `corrections.json` |
| Kennzahlen/Bericht (8 bis 10) | | Viewer, Export |
| Qualität und Vergleich (6, 11) | | Prüfstand, Analyse-Agenten |

Aufbau, damit das ohne Umbau wächst:
```
Einstiegspunkte:  CLI (heute) | Web-API (später) | Worker/Warteschlange (später) | Agenten (später)
                        │ rufen dieselben Anwendungsfälle auf
Anwendung:        Anwendungsfälle (Pipeline, Lauf starten, Kalibrieren, Kennzahlen ...) + Ports
Domäne:           Spiel, Clip, Lauf, Spur, Messung, Kalibrierung, Kennzahl (reine Daten und Regeln)
Infrastruktur:    Dateien/Bibliothek, Video, Modelle, Renderer (später: Objektspeicher, Datenbank)
```
Die vier Schichten aus CLAUDE.md bleiben unverändert (`cli -> infrastructure -> application -> domain`). Neue Einstiegspunkte (API, Worker) wären wie `cli.py` Verdrahtung und kämen nach Rücksprache und Eintrag in `docs/entscheidungen/` dazu. Agenten lesen Kennzahlen und Qualitätsberichte aus den Dateien und erkennen nichts im Bild.

## A4. Querschnitt (gilt für alle Stufen)
- **Speicher:** Heute Dateien in `data\library\` (kein Git). Die Bibliothek ist ein Port; später Objektspeicher plus Datenbank ohne Änderung der Stufen.
- **Konfiguration:** Standard, eigene Datei, Aufnahme-Profil, Aufruf-Argumente; das Ergebnis steht in `run.json`. Neue Aufnahme-Profile sind Daten, kein Code.
- **Versionen:** `schema_version` in jeder Datei; Modell- und Bibliotheksversionen im Ergebnis eines Laufs.
- **Fortschritt und Wiederaufnahme:** Jeder Lauf zeigt je Stufe "fertig/offen"; ein Abbruch lässt sich ab der letzten fertigen Stufe fortsetzen. Heute nicht vollständig (Abschnitt 6, "Lauf-Ordner").
- **Qualität und Messbarkeit:** Prüfstände (Testset, ID-Wechsel-Kandidaten, später beschriftete Spuren) laufen gegen dieselben Dateien wie der Anwender.
- **Datenschutz:** Keine Namen, keine Rohdaten im Git oder bei externen Diensten.

## A5. Abweichungen und Lücken gegenüber dem heutigen Stand (zur Entscheidung)
1. **Mannschaften im Spiel** (`match.json`) fehlen. Entschieden: Der Anwender wählt seine Mannschaft, Auswertung aus deren Sicht. Umsetzung als Vorschlag in `docs/entwuerfe/zielbild-entscheidungen.md`.
2. **Korrekturen** als eigene Datei sind in keiner Spezifikation vorgesehen. Ohne sie bleiben Fehlzuordnungen dauerhaft in den Kennzahlen.
3. **Aufnahmeprüfung (Stufe 1)** steht in der Woche-1-Spezifikation nur als T4b (Kamerabewegung, umgesetzt). Abschnitte und das Ausschließen von Jubel-/Zoomabschnitten sind im Brief verlangt, in keiner Aufgabe verplant.
4. **Spielfeldfilter** (Woche 2) braucht die Kalibrierung; bis dahin verfälschen Ordner/Bank die Spurzahlen. Der Rasen-Filter (T5c2b) ist ein Übergang und kein Spielfeldfilter.
5. **Tracker in `application/`** statt `infrastructure/` (siehe Abschnitt 6): Bei mehreren Trackern wird das wieder aktuell.
6. **`matchstats run`** ist der älteste Pfad und duplizierte den Ablauf von `track`. Bei der ersten Stufe, die ihn berührt (T5/T6), sollte er entweder auf den neuen Ablauf zeigen oder entfallen.

Zielbild (Teil A) von dir bestätigt am 2026-11-20. Die Umsetzung jeder Lücke bleibt eine eigene Entscheidung, Vorschläge in `docs/entwuerfe/zielbild-entscheidungen.md`.

# Teil B: Stand heute

## 1. Schichten

Abhängigkeiten zeigen nur nach innen: `cli` -> `infrastructure` -> `application` -> `domain`. `tests/test_architecture.py` prüft das automatisch.

| Schicht | Ordner in `src/matchstats/` | Inhalt heute | darf importieren |
|---|---|---|---|
| domain | `domain/` | Reine Datentypen und Regeln: `Settings`, `RunResult`, `Detection` (IoU, NMS), Tracking-Typen (`tracking.py`: `FrameDetections`, `TrackPoint`, `Track`, `DetectionsDoc`), Kamera-Typen (`camera.py`: `CameraMotion`, `CameraPath`, `NO_CAMERA`, `CameraDoc`), Team-Typen (`teams.py`: `TeamPrediction`, Verwechslungstabelle, Trefferquote, beste A/B-Zuordnung; T5b1: `TrackTeam`, `TeamsDoc`, `vote_track`, `select_sample_points`, `tracks_fingerprint`, `class_change_share`; T5c2b: `ground_share`, `off_field`, `track_ground_share`, `is_off_field`), Bildbereiche der Teamzuordnung (`team_regions.py`: Rumpf und Fußstreifen einer Box, ganze Pixelgrenzen; T5c2a), Bibliotheks-, Testset-, Mess- und Kachel-Typen. Keine Dateizugriffe | nur domain |
| application | `application/` | Ablauf und Ports: Port `Detector`, `TiledDetector`, `evaluate_detector`, Port `Library`, Port `Tracker` mit `ByteTrackLikeTracker` (`tracker.py`), Stufen `detect_stage`, `camera_stage` und `track_stage` mit den Ports `FrameSource`, `CameraMotionEstimator` und `StageStore` (`tracking_stages.py`), `summarize_tracks`, Port `TeamClassifier` (`team_classifier.py`), Port `GroundCheck` (`ground_check.py`, T5c2b: Rasenanteil unter den Füßen je Box), Teammessung `evaluate_teams` (`team_evaluation.py`), Stufe `team_stage` mit eigenem Port `TeamsStore` (`team_stage.py`), Teamzusammenfassung `summarize_teams` (T5b2) | domain, application |
| infrastructure | `infrastructure/` | Außenwelt: Parameter laden, Video bildweise lesen (OpenCV), Detektoren (RF-DETR, YOLO), Dateien schreiben und lesen, Darstellung (Video, Kontaktbögen), Bibliothek als Dateien, Kamera-Schätzung (`opencv_camera.py`), Verdrahtung des Track-Laufs (`tracking_job.py`), Farbverfahren der Teamzuordnung (`color_team_classifier.py`, reines NumPy), Rasen-Prüfung je Box (`grass_ground_check.py`, Name `grass-hsv`, T5c2b), Farbraum RGB -> CIE-Lab und HSV sowie Rasenmaske (`color_space.py`, reines NumPy; T5c2a/T5c2b), Teambericht (`team_report.py`), Verdrahtung der Teammessung (`evaluation_job.py`: `run_team_evaluation`), Auswahl der Teamverfahren mit Namen (`team_factory.py`, T5b2) | domain, application |
| cli | `cli.py`, `__main__.py` | Argumente lesen, Schichten verdrahten, Ergebnis melden. Keine Logik | alles |

Begriffe:
- **Port**: Schnittstelle, also die Festlegung, was ein Baustein können muss. Die Stufen kennen nur den Port, nicht die Umsetzung (RF-DETR, OpenCV).
- **Stufe**: ein Verarbeitungsschritt mit fester Ein- und Ausgabedatei. Heute: Erkennung, Kamerabewegung, Spurbildung und Teams. Danach folgt die Darstellung (Video und Bilder).
- **Spur (Track)**: Folge von Boxen einer Person mit gleichbleibender ID über die Zeit. Bilder ohne Erkennung werden überbrückt und als `visible: false` markiert.
- **Kamerabewegung und Kamerapfad**: Schwenk, Drehung und Zoom der Kamera von einem Bild zum nächsten, als 2x3-Matrix. Dazu werden Bildpunkte mit Lucas-Kanade (verfolgt Punkte von Bild zu Bild) verfolgt und mit RANSAC (passt eine Bewegung an und verwirft Ausreißer wie bewegte Spieler) geschätzt. Der Kamerapfad verkettet die Schritte. Fehlt eine Schätzung, steht `null` (unbekannt, nicht "keine Bewegung").
- **Stufen-Cache**: Die Erkennung wird wiederverwendet, wenn die gespeicherte Datei zu Parametern und Video passt. Siehe Abschnitt 3.
- **Bibliothek**: Ordner `data\library\` mit Spielen, Clips und Läufen, als JSON-Dateien, keine Datenbank.
- **Spiel / Clip / Lauf**: Spiel (ID, Name, Datum); Clip (Video eines Spiels, mit Halbzeit und Aufnahme-Profil); Lauf (`run-001`, ... Ordner für einen Verarbeitungslauf auf einem Clip).
- **Parameter-Schichtung**: Standard (`default.toml`), dann eigene Datei (`--config`), dann Profil (`clip.json`), dann Aufruf-Argumente. Die spätere Schicht gewinnt. Unbekannte Schlüssel werden mit Namen abgelehnt.
- **schema_version**: Zahl in jeder JSON-Datei. Eine andere Version führt zu einer klaren Fehlermeldung, nie zu einem Raten.

## 2. Bausteine (CLI-Befehle und Module)

| Baustein | Datei | Eingabe | Ausgabe |
|---|---|---|---|
| CLI `track` (neu in T4) | `cli.py` -> `infrastructure/tracking_job.py` | `--game`, `--clip`, `--variant whole\|tiles`, `--run run-NNN` (optional), `--no-render`, `--camera`/`--no-camera`, `--config`, `--library` | Neuer Lauf (oder bestehender) im Clip-Ordner, siehe Abschnitt 3 |
| CLI `run` (T6) | `cli.py` -> `infrastructure/tracking_job.py` (`run_video_job`, gleiche Stufen wie `track`) | Video, `--out` (Pflicht), `--config`, `--no-render` | Ordner mit `detections.json`, `camera.json`, `tracks.json` (v2), `teams.json`, `summary.json` (v4), `render\`. Ohne Bibliothek, Profil `unbekannt`, kein `run.json`, kein Stufen-Cache. Bricht ab, wenn der Ordner schon Ergebnisse enthält. Der Platzhalter `application/pipeline.py` ist gelöscht |
| CLI `match add`, `clip import`, `clip list` | `cli.py`, `file_library.py`, `clip_table.py` | Spiel-ID, Video, Profil | `match.json`, Clip-Ordner mit Kopie des Videos und `clip.json` (fps, Auflösung, Länge per ffprobe) |
| CLI `evaluate` | `cli.py`, `evaluation_job.py`, `evaluation_report.py` (schreibt den Bericht) | `--game --half` (Bibliothek) oder `--testset --images` (alt) | `report.json`, `report.md`, `overlays\` |
| CLI `evaluate-teams` (neu in T5a) | `cli.py`, `evaluation_job.py` (`run_team_evaluation`), `application/team_evaluation.py` | `--game --half --out` (Pflicht), `--overlays` (Standard 6), `--config`, `--library` | `team_report.json`, `team_report.md`, `overlays\` (Fehler zuerst, rot) |
| Stufe Teams je Spur (T5b1) | `application/team_stage.py` (`team_stage`, Port `TeamsStore`), Typen und Abstimmung in `domain/teams.py`, Dateien in `infrastructure/stage_files.py` | `tracks.json` (als `RunResult`), Video (`FrameSource`), `TeamClassifier`, `GroundCheck` | `teams.json`. Läuft im `track`-Befehl (T5b2), kein eigener CLI-Befehl |
| Auswahl der Teamverfahren (T5b2) | `infrastructure/team_factory.py` (`build_team_classifier`, `build_ground_check`) | Einstellungen | Klassifikator `color-lab` und Rasen-Prüfung `grass-hsv` mit ihrem Namen (Cache-Schlüssel) |
| Teamzuordnung (T5a, Merkmal K3 seit T5c2a) | Port `application/team_classifier.py` (`TeamClassifier`), Umsetzung `infrastructure/color_team_classifier.py` (Name `color-lab`), Typen `domain/teams.py` | Mengen pro Clip: Bilder und Boxen (Box i in Bild i; Bild darf ein Ausschnitt mit Fußstreifen sein) | je Box Klasse (`team_a`, `team_b`, `goalkeeper`, `referee`) und Sicherheit, oder `None` (unbekannt) |
| Rasen-Filter je Spur (T5c2b) | Port `application/ground_check.py` (`GroundCheck`), Umsetzung `infrastructure/grass_ground_check.py` (Name `grass-hsv`), Rasenmaske `infrastructure/color_space.py` (`grass_mask`), Spur-Regel `domain/teams.py` | Ausschnitte der Stichproben (Box plus Fußstreifen) | Rasenanteil je Box (0 bis 1, `null` wenn nicht messbar); Spur-Median; unter `team_ground_min_share` -> `off_field` |
| CLI `sample-frames` | `cli.py`, `frame_sampler.py`, Auswahlregel in `domain/sampling.py` | Videos, `--out`, `--count` | PNGs + `manifest.json`. **Nicht** an die Bibliothek angebunden (siehe 6) |
| Stufe Erkennung | `application/tracking_stages.py` (`detect_stage`) | `FrameSource` (jedes N-te Bild), `Detector`, `StageStore` | `detections.json` |
| Stufe Kamerabewegung (T4b) | `application/tracking_stages.py` (`camera_stage`), Port `application/camera_estimator.py`, Umsetzung `infrastructure/opencv_camera.py` | Video, jedes Bild (verkleinertes Graubild) | `camera.json` (je Bild 2x3-Matrix oder `null`) |
| Kamerapfad | `domain/camera.py` (`CameraPath`, `NO_CAMERA`) | `camera.json` | verkettet die Bewegungen zwischen zwei Bildern; Tracker verschiebt seine Vorhersage damit |
| Stufe Spurbildung | `application/tracking_stages.py` (`track_stage`) + `application/tracker.py` | `detections.json` und `camera.json` (optional), `Tracker` | `tracks.json` |
| Kennzahlen | `application/track_summary.py` | Spuren, Kandidaten | Teil von `summary.json` |
| ID-Wechsel-Kandidaten | `domain/id_switch.py` (`find_id_switch_candidates`) | Spuren, fps, Bildgröße, Parameter `switch_*` | `id_switch_candidates.json`, Vergleichsbilder `render\switches\switch_NNN.png` |
| Videoquelle | `infrastructure/video_source.py` (`OpenCvFrameSource`) | Video | Bild für Bild (ein Bild im Speicher), prüft, ob das Video vollständig lesbar ist |
| Dateien der Stufen | `infrastructure/stage_files.py` (`FileStageStore`) | Lauf-Ordner | `detections.json`, `camera.json`, `teams.json` (T5b1, v2 seit T5c2b) lesen/schreiben; `tracks.json` über `result_store.py` |
| JSON ohne halbe Dateien | `infrastructure/json_io.py` | Daten | Erst `.tmp`, dann umbenannt |
| Darstellung | `infrastructure/track_render.py` | Video, Spuren, Teams | `render\tracks.mp4` (halbe Geschwindigkeit, Box + ID; gesehene Boxen dick, überbrückte dünn; seit T5b2 Teamfarben, siehe Abschnitt 3), `render\sheet_*.png` (alle 2 s). Deterministisch aus den Daten |
| Verdrahtung Track-Lauf | `infrastructure/tracking_job.py` (`run_track_job`) | Bibliothek, Clip, Variante, Konfiguration | Lauf-Ordner, `summary.json` (v4). Baut den Detektor erst, wenn wirklich erkannt werden muss; führt seit T5b2 die Teamstufe aus |
| Detektor-Port und Detektoren | `application/detector.py`; `infrastructure/rfdetr_detector.py`, `yolo_detector.py` | Bild (RGB) | Personenboxen (`Detection`: Box in Pixeln, Score). RF-DETR ist Hauptdetektor; YOLO nur mit Extra `[yolo]` (AGPL) |
| Kacheln | `domain/tiling.py`, `application/tiling.py` (`TiledDetector`) | Bild | Boxen im Bild-Koordinatensystem, Doppelte per NMS entfernt. **Im `track`-Befehl nicht am echten Clip getestet** |
| Erkennung als Datentyp | `domain/detection.py` | Boxen mit Score | `Detection`, Überlappung (`iou`), Entfernen von Doppelten (`non_max_suppression`) |
| Messregeln | `domain/metrics.py`, `application/evaluation.py` | Erkennungen, Beschriftungen | Treffer (IoU >= 0,5), Recall, Precision, nah/fern. Fehlende Werte bleiben `None` |
| Parameter | `domain/settings.py`, `infrastructure/config_loader.py` (`load_settings`), `infrastructure/default.toml` | Dateien, Profil, Aufruf | `Settings` (Abschnitt 4) |
| Bibliothek | `domain/library.py`, `application/library.py` (Port), `infrastructure/file_library.py` | Bibliotheksordner | Liest und schreibt die JSON-Dateien. Import überschreibt nie einen Clip |
| Testset | `domain/testset.py`, `infrastructure/testset_loader.py` | `coco.json` | Beschriftete Bilder; Formatfehler werden gemeldet |
| Beschriftungswerkzeug (extern) | `tools/start_labelstudio.ps1`, `docs/labelstudio/config.xml` | Bilder | COCO-Export. Kein eigener Code |
| Migration (einmalig) | `tools/migrate_t3b.py` | alte T1 bis T3-Ordner | `spiel-001` mit clip1 bis clip3 |

`python -m matchstats ...` startet dasselbe wie das Kommando (`__main__.py`).

## 3. Datenfluss

**Track-Lauf (T4 mit Kamerabewegung aus T4b, `matchstats track --game spiel-001 --clip clip1`):**
```
data\library\spiel-001\clip1\clip.mp4 + clip.json   (Video nur lesen; Profil-Überschreibungen gelten bei neuem Lauf)
  |  Neuer Lauf: Settings = default.toml + --config + clip.json; run.json wird angelegt
  |  Mit --run run-NNN: Settings aus run.json (--config wird mit Warnung ignoriert)
  v
Stufe 1  Erkennung (detect_stage): jedes detect_every-te Bild -> RF-DETR -> Filter detect_min_score
         Cache: detections.json wird wiederverwendet, wenn stage_params (Detektor, Variante, Modell,
         detect_every, detect_min_score, Kachelwerte) UND Video (Dateiname, Bildanzahl, Bildgröße) gleich sind.
         Dann wird weder das Video gelesen noch der Detektor gebaut (summary: detections_reused = true).
  -> run-NNN\detections.json
  v
Stufe 1b Kamerabewegung (camera_stage, nur wenn `camera_compensation` an ist): liest jedes Bild des Videos, schätzt Schwenk/Zoom
         Cache: camera.json wird wiederverwendet, wenn `camera_downscale`, `camera_min_quality`, `camera_max_features` und das Video gleich sind.
  -> run-NNN\camera.json
  v
Stufe 2  Spurbildung (track_stage): liest detections.json und camera.json (ohne Ausgleich: nur detections.json), läuft immer neu (Sekunden)
  -> run-NNN\tracks.json
  v
ID-Wechsel-Kandidaten (domain/id_switch.py): aus den Spuren, läuft immer neu
  -> run-NNN\id_switch_candidates.json
  v
Stufe 4  Teams (team_stage, T5b2): läuft immer, auch mit --no-render. Je Spur Stichproben, Teamklasse
         (color-lab, Name im Cache-Schlüssel), Rasen-Filter (grass-hsv, off_field). Cache: teams.json wird
         wiederverwendet, wenn Parameter, Klassifikatoren und Spuren gleich sind (summary: teams_reused = true, stage_seconds.teams = null)
  -> run-NNN\teams.json
  v
Darstellung (optional, --no-render schaltet ab): Spuren in Teamfarbe, Wechselmarke
  -> run-NNN\render\tracks.mp4, render\sheet_NNNNNN.png, render\switches\
  v
Kennzahlen -> run-NNN\summary.json (v4: Spuren, pro Minute, mittlere Länge, Anteil gesehen, ID-Wechsel-Kandidaten pro Spur-Minute, Teamzähler, Wechselrate, Laufzeiten)
```
Regel: Jede Stufe speichert ihr Zwischenergebnis auf Platte. Kennzahlen werden aus gespeicherten Daten berechnet, nicht aus dem Video.

**Bibliotheks-Ast (T3b, Messung):** `matchstats evaluate --game spiel-001 --half 1` misst alle Clips der Halbzeit mit Testset in einem Bericht (eine nah/fern-Grenze). Schreibt in `--out`, nicht in den Lauf.

**Team-Ast (T5a, Messung, `matchstats evaluate-teams --game spiel-001 --half 1 --out ...`):**
```
testset\coco.json + Bilder (je Clip der Halbzeit, beschriftete Boxen mit Klasse)
  -> TeamClassifier (je Clip ein Aufruf über alle Boxen): zentraler Rumpf, Farbe in CIE-Lab/100 (Median); Rasen entfernt
     (adaptiv: Rasenfarbe aus dem Fußstreifen neben und unter den Füßen; sonst HSV-Maske); k-Means
  -> Rasen-Filter je Box (T5c2b): Rasenanteil unter den Füßen; Boxen unter team_ground_min_share fallen raus (zählen nicht, `rejected` im Bericht)
  -> Gruppen: zwei größte = Teams, weitere große -> näheres Team, kleine -> Schiedsrichter/Torwart
  -> je Clip bessere A/B- und Torwart/Schiedsrichter-Zuordnung anhand der Wahrheit (Orakel, optimistisch)
  -> --out\team_report.json, team_report.md, overlays\
```
Keine Stufe im Lauf-Ordner, kein Video, nicht an Spuren angebunden. Begriff **Orakel**: Die Zuordnung "welche Farbgruppe ist Team A" wird mit der Wahrheit festgelegt; echte Läufe haben diese Hilfe nicht.

**Teams je Spur (T5b1, Stufe `team_stage`; seit T5b2 Teil des `track`-Laufs, siehe oben):**
```
tracks.json (RunResult) + Video (ein Durchlauf, nur Bilder mit gemeinsamer Schrittweite per gcd)
  -> je Spur: erst Filter (gesehen, Boxhöhe >= team_vote_min_box_height; 0 = aus), dann bis zu team_samples_per_track Punkte gleichmäßig aus den geeigneten gewählt
  -> Ausschnitte (Kopien) um Box und Fußstreifen (Ausschnitt schneidet Box plus Fußstreifen aus, T5c2a); ein classify-Aufruf je Clip (TeamClassifier gruppiert über alle Stichproben)
  -> Rasen-Filter je Spur (T5c2b): je Stichprobe Rasenanteil unter den Füßen (GroundCheck), Median je Spur; liegt er unter team_ground_min_share -> `off_field`: label null, zählt nicht mit; kein Rasen messbar -> kein Ausschluss
  -> Abstimmung je Spur: Mehrheit der bekannten Stimmen, mindestens team_min_votes, sonst label null
  -> run-NNN\teams.json
```
**Darstellung der Teams (T5b2, `track_render.py`):** `team_a` Blau, `team_b` Rot (willkürliche Namen, keine Trikotfarben), Torwart Gelb, Schiedsrichter Grau, `null` Weiß, `off_field` Magenta. Wechselmarke Cyan (ohne Teams Rot). Dünne Linie = überbrückt/nicht gesehen oder unsicher: `off_field`, ohne Klasse, oder jede Unsicherheit über `UNCERTAIN_ABOVE` (seit T6 0,0, vorher 0,5; siehe 0014).

Cache: `teams.json` wird wiederverwendet, wenn `stage_params` (alle `team_*` plus Klassifikatorname `classifier` und Rasen-Prüfung `ground_check`, T5c2b), Videoidentität (Dateiname, Bildanzahl) und der Spur-Fingerabdruck (sha256 über id, frame, x, y, w, h, visible) gleich sind; dann wird das Video nicht gelesen. Eine alte `teams.json` (Version 1, vor T5c2b) wird nicht wiederverwendet, sondern neu berechnet. Kein Orakel: "team_a" ist die größere Farbgruppe, nur die Trennung A gegen B zählt.

**Testset-Ast (T2) und Mess-Ast (T3, alt):** `sample-frames` -> Label Studio -> `coco.json` -> `evaluate --testset ... --images ...`.

**Ausgabe-Ast (`matchstats run <video> --out <ordner>`, T6):** Ablauf wie `track`, aber ohne Bibliothek. Dieselben Stufen laufen in `_run_stages`; `track` und `run` teilen sich diesen Code.
```
Video (direkt, kein clip.json) -> Profil "unbekannt" (Kameraausgleich an; --config schaltet ihn nicht ab)
  -> Prüfung: Ausgabeordner ist keine Datei und enthält keine Ergebnisse (sonst Abbruch, nichts wird geändert)
  -> Erkennung, Kamera, Tracking, Teams, Darstellung (ohne --no-render), summary.json v4
  -> <ordner>\detections.json, camera.json, tracks.json (v2), teams.json, summary.json, render\
```
Kein `run.json`, kein Stufen-Cache. Bekannte Grenzen: Abbruch mitten im Lauf hinterlässt einen Ordner mit Teilergebnissen, dann braucht es einen neuen Ordner. Ein Ausgabeordner, der sich nicht anlegen lässt, führt schon vor der Erkennung zum Abbruch.

**Geplant:**
```
Quelle (.MTS 1080i25) --T0, manuell mit ffmpeg/yadif--> Clips, progressiv 1080p25
  -> T6 Ausgabe: annotiertes Video + Spurdatei (Sichtbarkeit, Unsicherheit)  *(geplant; erweitert render/, baut nicht neu)*
  -> T7 Bericht: Kennzahlen, Laufzeiten, Beispielbilder        *(geplant)*
```

## 4. Dateiformate

Gemeinsam: UTF-8, Einrückung 2, `schema_version` als erstes Feld. Fehlende Werte sind `null`, nie 0. Pfade in der Bibliothek sind relativ zu `data\library\` und nutzen "/".

- `match.json` (v1): `{schema_version, id, name, date (JJJJ-MM-TT) oder null, notes}`.
- `clip.json` (v1): `{schema_version, id, match_id, half (1, 2 oder null), source_file, fps, width, height, duration_s, profile: {angle, camera_motion, notes}, settings: {}}`. `settings` sind Profil-Überschreibungen; der Import schreibt heute immer `{}`.
- `run.json` (v1): `{schema_version, id ("run-001"), created, clip_id, settings: {aufgelöste Parameter, inkl. track_*}}`.
- `detections.json` (v1, `domain/tracking.py`): `source`, `detector` (z. B. `rfdetr-small-whole`), `fps`, `frame_count`, `frame_size`, `stage_params` (Cache-Schlüssel), `versions` (Bibliotheken, Modell), `frames: [{frame, detections: [{x, y, w, h, score}]}]`. Nur Bilder mit `detect_every`, nur Scores >= `detect_min_score`.
- `camera.json` (v1, `domain/camera.py`, nur mit Kameraausgleich): `source`, `fps`, `frame_count`, `frame_size`, `stage_params` (Cache-Schlüssel), `versions`, `motions: [{frame, matrix, quality}]`. `frame` = Bild f (ab 1), `matrix` = 2x3-Matrix von Bild f-1 nach Bild f oder `null` (Schätzung fehlgeschlagen oder zu schwach, nicht 0), `quality` = Anteil der zur Bewegung passenden Punkte (0 bis 1) oder `null`.
- `tracks.json` (**v2**, `domain/result.py`; gleiches Format bei `track` und `run`, Schema-Test in `tests/test_run_cli.py`): `source`, `config` (aufgelöste Parameter inkl. aller `team_*`-Werte, seit T5b2 im Lauf; Schlüssel heißt hier `config`), `fps`, `frame_count`, `versions`, `tracks: [{id, points: [{frame, x, y, w, h, visible, score, uncertainty}]}]`. Punkte von erstem bis letztem Treffer; Lücken linear interpoliert (`visible: false`, `score: null`). `uncertainty` ist in T4 immer `null` (Platzhalter für T6). Version 1 wird mit Meldung abgelehnt.
- `id_switch_candidates.json` (v1): Liste `candidates` mit `old_id`, `new_id`, `end_frame`, `start_frame`, `distance_in_heights`. Nur Kandidaten, keine bestätigten Wechsel.
- `summary.json` (v4, `infrastructure/tracking_job.py`; neu in v3: `camera_compensation` an/aus und `camera_null_share`, der Anteil der Bilder ohne Kameraschätzung; `null` = ohne Ausgleich gelaufen, nicht 0; neu in v4 (T5b2): Teamzähler): `id_switch_candidates`, `track_minutes`, `id_switch_candidates_per_track_minute` und `track_count`, `tracks_per_minute`, `mean_track_seconds`, `visible_share`, `stage_seconds` (`detection`, `tracking`, `teams`, `render`; `null` = Stufe nicht gelaufen; `teams` ist `null` bei Cache-Treffer), `detections_reused`, `teams_reused`. Teamzähler (T5b2): `team_counts` (Spuren je Klasse `team_a`, `team_b`, `goalkeeper`, `referee`), `team_off_field_count` (vom Rasen-Filter ausgeschlossen), `team_null_count` (ohne Klasse, ohne `off_field`), `track_class_change_share` (Wechselrate, `null` ohne Spur mit Klasse). Ohne Spuren oder ohne fps bleiben Kennzahlen `null`.
- `team_report.json` (v1, `infrastructure/team_report.py`, Ausgabe von `evaluate-teams`): `versions` (python, numpy), `near_far_height_px` (Median der Boxhöhe), `parameters` (alle `team_*`), `clip_mappings` (je Clip: vorhergesagt -> gezählt als), `clip_groups` (je Clip: Boxen je Farbgruppe), `accuracy` (`total`, `per_class`, `near`, `far`; `null` ohne Boxen), `unknown` (Zahl, zählt als falsch), `confusion` (`total`, `near`, `far`; Zeilen = beschriftet, Spalten = vorhergesagt inkl. `unbekannt`). Seit T5c2b additiv `rejected` (`total`, `per_class`: Zahl der vom Rasen-Filter verworfenen Boxen je Klasse); die Schema-Version bleibt 1. `team_report.md` ist die lesbare Fassung. Nicht Teil eines Laufs.
- `teams.json` (**v2** seit T5c2b, `domain/teams.py`, `infrastructure/stage_files.py`, Stufe 4): `source`, `fps`, `frame_count`, `frame_size`, `stage_params` (Cache-Schlüssel: alle `team_*` plus `classifier` und `ground_check`), `tracks_fingerprint`, `versions`, `note`, `tracks: [{id, label, uncertainty, samples, votes, ground_share, off_field}]`. `label` = `team_a`, `team_b`, `goalkeeper`, `referee` oder `null` (weniger als `team_min_votes` bekannte Stimmen, nicht eine Zufallsklasse; bei `off_field` immer `null`). `uncertainty` = 1 minus Anteil der Siegerklasse an den bekannten Stimmen (0 bis 1, `null` ohne bekannte Stimme). `samples` = Zahl klassifizierter Stichproben, `votes` = Klasse -> Anzahl plus `unbekannt`. `ground_share` = Median der messbaren Rasenanteile der Stichproben (0 bis 1, `null` wenn keiner messbar). `off_field` = true, wenn der Median unter `team_ground_min_share` liegt (0 = Filter aus). Gleichstand entscheidet die Reihenfolge `team_a, team_b, goalkeeper, referee`. Eine fehlende oder abgeschnittene Datei lädt als `None`; eine Version 1 (vor T5c2b) wird ebenfalls als `None` behandelt und neu berechnet; eine andere unbekannte Version wirft `ValueError`.
- Erlaubte Profilwerte (`domain/library.py`): `angle` = `tribuene_hoch`, `seitenlinie`, `ecke`, `hinter_tor`, `sonstige`; `camera_motion` = `fest`, `schwenkt`, `schwenkt_und_zoomt` (ohne Angabe gilt `unbekannt`, mit Ausgleich an).

Parameter (`domain/settings.py`, Standardwerte, auch in `default.toml`):
- Erkennung: `detect_every` 5, `detector_model` "small", `score_threshold` 0,3, `tile_size` 640, `tile_overlap` 0,2, `nms_iou` 0,5.
- Kamera (T4b): `camera_compensation` (an/aus; Voreinstellung aus dem Aufnahme-Profil über `[camera_motion_presets]` in `default.toml`: fest = aus, schwenkt, schwenkt_und_zoomt, unbekannt = an). Schichtung: Standard -> Datei -> Aufnahme-Profil -> `clip.json` -> Aufruf (`track --camera`/`--no-camera`). `camera_downscale` 0,5, `camera_min_quality` 0,5, `camera_max_features` 300 (Startwerte, geraten).
- Tracking (T4): `detect_min_score` 0,1 (Filter bei der Erkennung), `track_high_score` 0,4 (ab hier darf eine Spur eröffnet werden), `track_match_iou` 0,3 (Mindest-Überlappung der Zuordnung), `track_max_lost_seconds` 1,5, `track_min_hits` 3 (Treffer bis zur Bestätigung), `track_edge_margin_px` 40 (Spur am Bildrand endet sofort).

- Teamzuordnung (T5a, alle `team_*`, Startwerte geraten): `team_upper_body_fraction` 0,5 (seit T5c2a: Unterkante des Rumpfs als Anteil der Boxhöhe), `team_min_box_height_px` 24, `team_min_box_width_px` 8, `team_grass_hue_range` [35, 85], `team_grass_min_saturation` 40, `team_cluster_count` 4, `team_outlier_max_share` 0,15, `team_min_cluster_distance` **0,15** (seit T5c2a in CIE-Lab/100; vorher 0,2 in RGB, Werte aus alten `--config`-Dateien haben also eine andere Skala), `team_min_pixels` 30.
- Farbmerkmal K3 (T5c2a, sechs neue Parameter, Startwerte an einer Halbzeit ausprobiert): `team_torso_top` 0,18 (Oberkante des Rumpfs, Anteil der Boxhöhe), `team_torso_width` 0,6 (mittlerer Anteil der Breite), `team_ground_strip_side` 0,5 (Fußstreifen seitlich, in Boxbreiten), `team_ground_strip_top` 0,9 und `team_ground_strip_bottom` 1,15 (Fußstreifen von/bis, Anteil der Boxhöhe), `team_grass_lab_distance` 0,12 (Rumpfpixel näher als dieser Abstand an der Rasenfarbe gelten als Rasen; 0 = aus, dann nur HSV-Maske). Alle sind Teil des Cache-Schlüssels von `teams.json`.
- Rasen-Filter je Spur (T5c2b, Startwerte geraten): `team_ground_min_share` 0,5 (Spuren mit Median-Rasenanteil darunter stimmen nicht mit; 0 = aus), `team_ground_min_rows` 3 (weniger Pixelzeilen des Streifens im Bild: Anteil gilt als nicht messbar). Beide im Cache-Schlüssel.
- Prüfung: `Settings` lehnt seit T5c2b nan und inf bei allen `team_*`-Zahlen ab.
- Teams je Spur (T5b1, Startwerte geraten): `team_samples_per_track` 8 (höchstens so viele gesehene Punkte je Spur), `team_min_votes` 3 (Mindestzahl bekannter Stimmen für eine Klasse).
- Abstimmungs-Mindesthöhe (T5c1): `team_vote_min_box_height` 0,0 (Pixel; 0 = aus). Nur Boxen ab dieser Höhe stimmen mit; der Filter gilt vor der Stichprobe. Weniger als `team_min_votes` Stimmen danach: Klasse `null`. Teil des Cache-Schlüssels. Geprüfter Wert 48; Standard bleibt 0 (Entscheidung des Auftraggebers), siehe `docs/entscheidungen/0011-teamzuordnung-t5c1.md`.

## 5. Wo was liegt

```
data\library\                          Bibliothek (Standard von --library), nie im Git
  spiel-001\
    match.json
    clip1\  clip.mp4, clip.json, testset\ (coco.json, images\)
            runs\run-001\  run.json, t3-ergebnis\                      (Migration)
            runs\run-002\  run.json, detections.json, tracks.json, summary.json, render\
            runs\run-003\  wie run-002
            runs\run-004\  wie run-003, ohne Kameraausgleich (T4b-Vergleich)
            runs\run-005\  wie run-002, mit camera.json (Kameraausgleich an)
    clip2\, clip3\  clip.mp4, clip.json, testset\
data\clips\, data\testset\, data\ergebnis\t3\   alte Ordner (T1 bis T3), unverändert
data\ergebnis\t5a_h1\                  Teammessung Halbzeit 1 (T5a): team_report.json, team_report.md, overlays\ (nicht im Git)
data\ergebnis\t5c2a_h1\                Teammessung Halbzeit 1 mit Merkmal K3 (T5c2a), gleiche Dateien (nicht im Git)
data\ergebnis\t5c2a_clip1\             Handlauf clip1 mit K3 ohne Rasen-Filter (T5c2a), Spurlauf (nicht im Git)
data\ergebnis\t5c2b_clip1\             Handlauf clip1 mit Rasen-Filter (T5c2b), Spurlauf (nicht im Git)
data\ergebnis\t6_clip1\                Ausgabe-Lauf `matchstats run` (T6), Ordner ohne run.json (nicht im Git)
```
- `src/matchstats/`: Code nach Schichten (Abschnitt 1). Neu in T4: `domain/tracking.py`, `domain/id_switch.py`, `application/tracker.py`, `application/tracking_stages.py`, `application/track_summary.py`, `infrastructure/video_source.py`, `stage_files.py`, `json_io.py`, `track_render.py`, `tracking_job.py`. Neu in T4b: `domain/camera.py`, `application/camera_estimator.py`, `infrastructure/opencv_camera.py`; `camera_stage` in `tracking_stages.py`, `camera.json` in `stage_files.py`. Hilfsskript `tools/plot_camera_motion.py` (Diagramm, nicht Teil der Pipeline).
- `tests/` (T4): `test_tracker_rules.py` (Zuordnungsregeln), `test_tracking_stages.py` (Stufen und Cache), `test_tracking_files.py` (Dateiformate), `test_track_settings.py`, `test_track_summary.py`, `test_id_switch_candidates.py`, `test_track_render.py`, `test_video_source.py`, `test_track_cli.py`, `test_cli_imports.py` (cv2/scipy erst beim `track`-Befehl geladen). T4b: `test_camera_domain.py`, `test_camera_estimator.py`, `test_camera_files.py`, `test_camera_settings.py`, `test_camera_stage.py`, `test_tracker_camera.py`. Dazu die älteren Tests und `test_architecture.py`.
- `pyproject.toml`: Extra `track` = `scipy` (BSD) und `opencv-python` (Apache 2.0). Für den echten Lauf braucht `track` zusätzlich Extra `detect` (RF-DETR, siehe README Zeile 69). Ob eine frische Umgebung mit `.[track]` allein läuft, ist **unklar** (nicht geprüft).
- `docs/entscheidungen/`: 0001 Schichten, 0002 Agententeam, 0003 Testset und Label Studio, 0004 Detektor und Kacheln, 0005 Bibliothek, 0006 Tracking in Stufen, 0007 ID-Wechsel-Kandidaten, 0008 Kamerabewegung (T4b), 0009 Teamzuordnung (T5a), 0010 Teams je Spur (T5b1), 0011 Mindesthöhe der Abstimmung (T5c1), 0012 Farbmerkmal K3 (T5c2a), 0013 Rasen-Filter je Spur (T5c2b).
- Neu in T5a: `domain/teams.py`, `application/team_classifier.py`, `application/team_evaluation.py`, `infrastructure/color_team_classifier.py`, `infrastructure/team_report.py`; erweitert `evaluation_job.py`, `image_io.py` (`save_team_overlay`), `settings.py`, `config_loader.py`, `default.toml`, `cli.py`. Tests: `test_teams_domain.py`, `test_color_team_classifier.py`, `test_team_evaluation.py`, `test_team_report.py`, `test_team_cli.py`.
- Neu in T5b1: `application/team_stage.py`; erweitert `domain/teams.py`, `infrastructure/stage_files.py` (`load_teams`/`save_teams`), `domain/settings.py`, `default.toml`. Tests: `test_teams_vote.py` (Abstimmung, Stichprobenwahl, Fingerabdruck), `test_team_crop.py` (Ausschnitt, gleiche Vorhersage wie Ganzbild), `test_team_stage.py` (Stufe und Cache), `test_stage_files_teams.py` (Dateiformat).
- Neu in T5c2a: `domain/team_regions.py` (Rumpf, Fußstreifen, Pixelgrenzen), `infrastructure/color_space.py` (RGB -> Lab, HSV); erweitert `color_team_classifier.py` (Merkmal K3), `team_stage.py` (`crop_box` mit Fußstreifen), `domain/settings.py`, `default.toml`. Tests: `test_color_feature_k3.py`, `test_color_space.py`, `test_team_regions.py`, `test_team_settings_k3.py`; erweitert `test_team_crop.py`, `test_color_team_classifier.py`, `test_team_stage.py`.
- Neu in T6: `infrastructure/tracking_job.py` (`run_video_job` und gemeinsames `_run_stages` für `track` und `run`); `application/pipeline.py` (leerer Platzhalter) gelöscht. Geändert: `cli.py` (Befehl `run`), `domain/result.py`, `domain/tracking.py`, `track_render.py` (`UNCERTAIN_ABOVE` 0,0), `README.md`. Tests: `test_run_cli.py` (u. a. Schema v2, Abbruch bei belegtem Ordner, Platzhalter weg); erweitert `test_cli.py`, `test_track_render_teams.py`.
- Neu in T5b2: `infrastructure/team_factory.py` (Auswahl der Teamverfahren mit Namen); erweitert `infrastructure/tracking_job.py` (Teamstufe, summary v4), `application/track_summary.py` (`summarize_teams`), `infrastructure/track_render.py` (Teamfarben, Wechselmarke Cyan), `cli.py`, `evaluation_job.py`. Tests: `test_team_summary.py`, `test_track_render_teams.py`, `test_track_teams_job.py`; erweitert `test_team_cli.py`, `test_track_cli.py`.
- Neu in T5c2b: `application/ground_check.py` (Port `GroundCheck`), `infrastructure/grass_ground_check.py` (Name `grass-hsv`), Rasenmaske `grass_mask` in `infrastructure/color_space.py`; erweitert `domain/teams.py` (Spur-Regel, `off_field`), `team_stage.py`, `team_evaluation.py` (Filter je Box), `evaluation_job.py`, `stage_files.py` (teams.json v2), `team_report.py` (`rejected`), `color_team_classifier.py`, `domain/settings.py`, `default.toml`. Tests: `test_grass_ground_check.py`, `test_ground_rule.py`, `test_team_ground_settings.py`, `test_team_stage_ground.py`; erweitert `test_color_team_classifier.py`, `test_stage_files_teams.py`, `test_team_cli.py`, `test_team_evaluation.py`, `test_team_report.py`, `test_team_settings_k3.py`, `test_team_stage.py`.

## 6. Noch nicht umgesetzt oder unklar

- **ID-Wechsel (AK T4):** nur als automatischer Indikator (Kandidaten pro Spur-Minute), **nicht** von Hand gezählt; `docs/berichte/t4-zaehlung.md` bleibt eine leere Vorlage (Archiv). Auf run-003: 59 Kandidaten, 2,9 pro Spur-Minute. Von 8 per Auge angesehenen Kandidaten wirken 6 echt und 2 falsch (Kamerabewegung, Gedränge). Das ist keine Messung der echten Fehlerrate; die Standardschwellen (1,0 s, 1,0 Boxhöhen) sind geraten.
- **Kamerabewegung (T4b): umgesetzt, nur der Teil Kamerabewegung.** Der Tracker verschiebt seine Vorhersage mit dem Kamerapfad. Interpolation der Zwischenbilder und Kandidatensuche rechnen weiter ohne Kamera. Abschnitte und das Ausschließen von Jubel-/Zoomabschnitten bleiben geplant.
  - Ergebnis clip1 (gleiche Erkennungen): ohne Ausgleich run-004: 59 Kandidaten, 2,90 pro Spur-Minute, 226 Spuren, mittlere Spurlänge 5,4 s (identisch zu run-003). Mit Ausgleich run-005: 6 Kandidaten, 0,25 pro Spur-Minute, 73 Spuren, mittlere Spurlänge 19,7 s. Null-Anteil 0 %. Kamera-Schätzung 65 s für 60 s Video.
  - Grenzen: Die Kandidaten erfassen nur Abrisse, keine Verwechslungen. In der Stichprobe (Kontaktbogen 30 s) ist eine Spur auf einen falschen Spieler gerutscht. Das ist ein Indiz, keine Fehlerrate. Die Startwerte für Kameraschätzung sind geraten.
- **Spielfeldfilter (Woche 2):** Zuschauer, Ordner und Bank erzeugen heute Spuren und verfälschen die Zahlen. Der Rasen-Filter (T5c2b) ist nur ein Übergang, kein Spielfeldfilter.
- **Kacheln (`--variant tiles`)** laufen im `track`-Befehl, sind aber nicht am echten Clip getestet. Laufzeit und Ergebnis sind **unklar**.
- **Stufen-Cache:** prüft Name, Bildanzahl und Größe des Videos, keinen Inhalts-Hash. Die gespeicherten `versions` werden beim Wiederverwenden nicht verglichen. Mit `--run` wird `detections.json` im selben Lauf überschrieben, wenn die Parameter nicht passen.
- **`--run`** nutzt die Einstellungen aus `run.json`; `--config` und `clip.json` werden dann ignoriert (Warnung bei `--config`). Fehlen in einer alten `run.json` `team_*`-Werte, gelten die heutigen Code-Standards (geprüft im Code: `Settings(**gespeicherte Werte)`, Rest Standard). Diese Standards können also von den Werten abweichen, mit denen der alte Lauf entstand.
- **Lauf-Ordner** wird vor der Erkennung angelegt (aus dem Code abgeleitet, nicht getestet). Bricht die Erkennung ab, bleibt ein Lauf ohne `summary.json` zurück.
- **Tracker-Umsetzung:** `ByteTrackLikeTracker` liegt in `application/` (wie im Entwurf beschlossen), nicht in `infrastructure/`. CLAUDE.md verlangt Implementierungen in `infrastructure/`. **Offen, Entscheidung des Leads.** Der Schichtentest prüft das nicht.
- **Probeläufe:** Im Repo belegt sind nur run-002 (0,5/2) und run-003 (0,4/3) über `summary.json`. Die Standardwerte stützen sich auf Probeläufe, deren Zahlen für 0,3/3 **unklar** (nicht im Repo) sind. Siehe `docs/entscheidungen/0006-tracking-stufen-und-dateien.md`.
- **Profil-Überschreibungen** (`clip.json` `settings`) wirken jetzt beim `track`-Befehl für neue Läufe. Der Import schreibt heute immer `{}`.
- **`matchstats run` (T6): umgesetzt, Ausgabe eines Einzelvideos.** Handlauf `data\ergebnis\t6_clip1\` (Angabe des Backends, nicht von der Dokumentation nachgemessen): Erkennung 447,7 s, Kamera 62,1 s, Tracking 0,57 s, Teams 16,0 s, Darstellung 56,8 s, zusammen rund 9,7 min für 60 s Video. 73 Spuren, team_a 26, team_b 21, Schiedsrichter 3, off_field 23, Wechselrate 46,0 %. `tracks.json` laut Backend feldgleich zu run-005. 23 von 50 Spuren mit Klasse sind dünn (Unsicherheit über 0). Zweiter Aufruf in denselben Ordner: Exit 2, nichts verändert.
  - Grenzen: Abbruch mitten im Lauf -> neuer Ordner nötig. Ein Ausgabeordner, der sich nicht anlegen lässt, führt schon vor der Erkennung zum Abbruch. Installationshinweis nur mit Fakes geprüft. Kein Test für einen erfolgreichen `python -m`-Lauf mehr. `uncertainty` bleibt in `tracks.json` `null` (Alternativen aus Erkennungsscore oder Teamunsicherheit verworfen, siehe 0014).
- **`sample-frames`** kennt keine Bibliothek (kein `--game`/`--clip`). Abweichung von T3b (AK 3), offen beim Lead. Wie das Testset eines neuen Clips im CLI entsteht, ist **unklar**.
- **Läufe:** Außer `track` legt kein CLI-Befehl einen Lauf an. `run-001` entstand durch die Migration.
- **Bewusst verschoben:** Verweis statt Kopie (`--link`), Deinterlacen und Schneiden beim Import, Oberfläche, Datenbank.
- **Messung:** eine Perspektive, ein Spiel (Testset), Score-Schwelle für die Messung fest 0,3.
- **Teamzuordnung (T5a): nur Messung auf beschrifteten Boxen, nicht auf Spuren.** Basislinie Halbzeit 1 (clip1 bis clip3): gesamt 66,1 %, nah 73,1 %, fern 59,2 %; team_a 84,4 %, team_b 66,9 %, Torwart 10,5 %, Schiedsrichter 0 %; 75 Boxen unbekannt. Torwart und Schiedsrichter sind praktisch nicht getrennt (nur über Gruppengröße unterschieden). In allen Clips gibt es eine dritte große Farbgruppe (87 bis 133 Boxen), Ursache **offen**. Parameter geraten. Die Zuordnung je Clip nutzt die Wahrheit (Orakel), die Zahlen sind optimistisch. Siehe `docs/entscheidungen/0009-teamzuordnung-t5a.md`. **Überholt durch T5c2a und T5c2b** (nächste Punkte).
- **Farbmerkmal K3 (T5c2a, nur Messung):** Ursache der Fehler war, dass Nicht-Spieler (Ordner, Bank, Rasenreste) eigene Farbgruppen besetzen und der RGB-Median im Rasen verwaschen wird. K3 nimmt den zentralen Rumpf, rechnet in CIE-Lab und entfernt Rasen adaptiv anhand des Fußstreifens. Testset H1 gesamt **93,0 %** (T5a: 66,1 %; team_a 97,2 %, team_b 94,9 %, Torwart 36,8 % (vorher 10,5 %, 34 von 57 landen in team_a), Schiedsrichter 89,5 %; nah 96,2 %, fern 89,8 %; 5 Boxen unbekannt). Die Zahlen stammen aus dem Messlauf des Backend-Engineers und sind hier nicht neu gemessen. Vorbehalt: aus 8 Varianten auf demselben Spiel und derselben Halbzeit gewählt, Werte geraten. Auf clip1 als Spurlauf war die Wechselrate **schlechter** (53,4 % statt 45,2 %). Siehe `docs/entscheidungen/0012-teamzuordnung-t5c2a.md`.
- **Rasen-Filter je Spur (T5c2b): umgesetzt, Messung; seit T5b2 im `track`-Lauf.** Ausgeschlossen werden Spuren, deren Median-Rasenanteil unter den Füßen unter `team_ground_min_share` (0,5) liegt; sie stimmen nicht mit (`off_field`, Klasse `null`). Testset H1 ohne / mit Filter: gesamt 93,0 / 92,5 %; nah 96,2 / 95,6 %; fern 89,8 / 89,3 %; team_a 97,2 / 96,3 %; team_b 94,9 / 94,8 %; Torwart 36,8 / 36,8 %; Schiedsrichter 89,5 / 88,7 %; unbekannt 5 / 15 Boxen; 10 Boxen verworfen (team_a 5, team_b 3, Schiedsrichter 2). Spurlauf clip1 (`data\ergebnis\t5c2b_clip1\`): team_a 26, team_b 21, Torwart 0, Schiedsrichter 3, `null` 23 (alle `off_field`); Wechselrate 46,0 % (23 von 50 Spuren mit Klasse) gegen 53,4 % (39 von 73) ohne Filter. Der Nenner unterscheidet sich, die Zahlen sind nicht direkt vergleichbar. Sichtprüfung des Leads an allen Spuren: alle 23 ausgeschlossenen sind Nicht-Spieler (Ordner, Fotografen, Zuschauer); von den 50 mit Klasse sind 34 richtig, 0 Feldspieler stabil falsch, 2 Torwart-Spuren in team_a, 14 gemischt (vermutlich Tracker-ID-Wechsel oder Verdeckung). Keine Torwart-Spur mehr. Laufzeit 8,3 s, mit Cache 0,32 s. Die Messung ist nicht von der Dokumentation nachgeprüft. Siehe `docs/entscheidungen/0013-rasenfilter-t5c2b.md`.
- **Teams im Lauf (T5b2): umgesetzt.** `matchstats track` führt die Teamstufe aus und schreibt `teams.json`; `summary.json` v4; Spuren in Teamfarbe. Messwerte clip1 run-005 (Angabe des Leads, nicht von der Dokumentation nachgemessen): team_a 26, team_b 21, Schiedsrichter 3, off_field 23, Wechselrate 46,0 %; Teamstufe 8,8 s, Darstellung ca. 85 s.
  - Sichtprüfung des Leads an 6 Kontaktbögen (grob, keine Messung): gut: die meisten weißen Spieler blau, dunkle rot, Linienrichter grau; auf Spielern in diesen 6 Bildern kein Magenta. Schlecht: Spur 7 und 12 weiß in Rot (t=0), Spur 7 und 22 (t=12); Schiedsrichter Spur 6 blau (dünn); Spur 36 rot dick (Unsicherheit genau 0,5); Torwart Spur 55 blau und dick; Spuren 61 und 1 blau auf dunklem Spieler (vermutlich ID-Wechsel oder Überlappung, nicht geprüft); einige Spieler ohne Rahmen. Die dünne Linie zeigt gemischte Spuren praktisch nicht (nur Spur 6 dünn von 23 mit gemischten Stimmen). Graue Rahmen sind kontrastarm.
- **Teams je Spur (T5b1): Stufe, seit T5b2 im Lauf.** Handlauf clip1 (run-005): 73 Spuren, team_a 24, team_b 49, Torwart 0, Schiedsrichter 0, `null` 0; **Anteil Spuren mit wechselnder Klasse 45,2 %** (573 Stichproben, 14,6 s, Cache-Treffer 0,38 s). Das ist hoch (Schwelle 30 % geraten); ob die Schwelle oder das Verfahren der Maßstab ist, ist **offen** und vor T5b2 zu klären. Gruppierung je Spur-Stichproben statt je Bild wie in T5a, daher ist das Gewicht von `team_outlier_max_share` verändert (Messrisiko). Siehe `docs/entscheidungen/0010-teams-je-spur-t5b1.md`.
- **Abstimmungs-Mindesthöhe (T5c1): Filter vorhanden, Standard aus.** Mit 48 px auf clip1: Wechselrate 45,2 % -> 20,3 %, 4 Spuren `null`; Testset H1 71,6 % bei 61,4 % Abdeckung (Basis 66,1 %). **Kein Nachweis besserer Zuordnung:** auf clip1 fallen die Mannschaften zusammen (Spieler beider Trikotfarben bei team_a, team_b meist Nicht-Spieler); nur 10 von 73 Spuren angesehen. Ursache (Gruppierung) war Thema von T5c2. Siehe `docs/entscheidungen/0011-teamzuordnung-t5c1.md`.
- **Ausgabe (T6), Bericht (T7):** geplant, nicht vorhanden.
