# Anforderungen und Scope (Schritt 02, 13.12.2026)

Grundlage: `docs/projektumfang.md` (verbindlich), `docs/woche1-spezifikation.md` (AK und Messregeln), `docs/pitch.md` (Wünsche aus Schritt 01).
Regel: **"erfüllt" nur mit Beleg** (Test, Datei oder Messung). Testlauf am 13.12.2026: `pytest` 928 grün, 1 übersprungen (`tests/test_library_real.py`, langsam, nur mit `MATCHSTATS_SLOW=1`), `ruff check .` grün.

## Begriffe
- **Anforderung:** Was das System können soll, in einem Satz. Beispiel: "Spieler behalten über die Zeit dieselbe ID."
- **Abnahmekriterium (AK):** Wie man prüft, dass die Anforderung erfüllt ist, so konkret, dass man ja/nein sagen kann. Beispiel (T4b, AK 1): "Verschieben sich alle Boxen gemeinsam (Schwenk), bleiben die IDs erhalten." Beleg: `tests/test_tracker_camera.py::test_tracker_keeps_ids_when_camera_pans`.

## Funktionale Anforderungen

| ID | Anforderung | Abnahmekriterium (kurz) | Status | Beleg |
|---|---|---|---|---|
| F1 | Clips liegen als progressive 1080p25-Videos vor (T0) | 3 Clips, `field_order=progressive` | erfüllt | lokal `data/clips/clip1..3.mp4` (nicht im Git); ffprobe-Prüfung nicht neu wiederholt |
| F2 | Ein Befehl startet die Verarbeitung (T1) | `matchstats run clip.mp4 --out ergebnis/`; frischer Klon läuft nach README | teilweise | `tests/test_run_cli.py`; frischer Klon **nicht neu geprüft** (kommt mit Docker/README) |
| F3 | Testset mit 60 beschrifteten Bildern (T2) | 60 Bilder, 20 je Clip, 4 Klassen, Formattest | erfüllt | `tests/test_testset_real.py` |
| F4 | Personen erkennen hinter austauschbarer Schnittstelle (T3) | Recall/Precision gesamt und nah/fern, Zeit pro Bild für 4 Varianten | erfüllt | `docs/entscheidungen/0004-...md` (z. B. RF-DETR Ganzbild: Recall 81,7 %, Precision 72,2 %, 0,49 s/Bild); `tests/test_architecture.py::test_detector_libraries_stay_in_infrastructure` |
| F5 | Spiel/Clip/Lauf-Bibliothek mit Profil und Parameter-Schichtung (T3b) | AK 1 bis 4 | erfüllt | `tests/test_library_domain.py`, `tests/test_settings_layering.py`; AK 3: `tests/test_library_real.py` (läuft nur mit `MATCHSTATS_SLOW=1`, heute **nicht** gelaufen) |
| F6 | Konstante IDs über die Zeit (T4) | Kandidaten für ID-Wechsel pro Spur-Minute automatisch, Stichprobe geprüft | erfüllt | `tests/test_id_switch_candidates.py`; `docs/entscheidungen/0007-...md` |
| F7 | Kamerabewegung ausgleichen (T4b) | AK 1 (künstliche Daten), AK 2 (clip1 mit/ohne Ausgleich) | erfüllt | `tests/test_tracker_camera.py`; `docs/entscheidungen/0008-...md` (2,90 → 0,25 Kandidaten pro Spur-Minute; Indiz, keine Fehlerrate) |
| F8 | Teamzuordnung über Trikotfarben (T5) | Anteil richtig auf 60 Bildern im Bericht | erfüllt (eingefroren) | `tests/test_team_evaluation.py`; `docs/entscheidungen/0013-...md` (92,5 % mit Filter, Torwart nur 36,8 %; Zahl vom Lead, nicht nachgemessen) |
| F9 | Annotiertes Video plus Spurdatei mit Sichtbarkeit und Unsicherheit (T6) | Schema-Test der Spurdatei | erfüllt | `tests/test_run_cli.py::test_tracks_json_of_run_follows_schema_version_2`; `uncertainty` ist noch immer `null` (0014) |
| F10 | Bericht mit Kennzahlen, Laufzeiten, 6 Beispielbildern, Entscheidung (T7) | Bericht liegt vor, Entscheidung begründet | offen | - |
| F11 | Manuelle Kalibrierung auf einem Clip (≥ 4 Punkte, ein Schlüsselbild) | Positionen in Metern | offen | - |
| F12 | Draufsicht (Minimap-Video) und Heatmap-Bild für einen Clip | Dateien erzeugbar, deterministisch aus Daten | offen | - |
| F13 | Start mit `docker compose` | Pipeline läuft im Container | offen | kein `Dockerfile` vorhanden |
| F14 | CI (GitHub Actions) für Tests und Linting | grüner Lauf | offen | kein `.github/` vorhanden |
| F15 | README mit Demo-GIF, Architekturbild, Messzahlen, Grenzen | README vollständig | offen | `README.md` vorhanden, aber noch nicht in dieser Form |
| F16 | Kleine API mit Hintergrund-Worker | - | später entscheiden | Projektumfang Punkt 5 |

### Wünsche aus Schritt 01 (entschieden vom Entwickler am 13.12.2026)

| ID | Wunsch | Entscheidung | Begründung |
|---|---|---|---|
| W1 | Automatische, grob geschätzte Kalibrierung (Keypoint-Modell) | gestrichen für das MVP; höchstens ein kurzer Spike nach der Heatmap | hohes Risiko, 5 h pro Woche bis Februar |
| W2 | PDF-Bericht für Trainer | gestrichen | Bericht als Markdown oder Bild reicht für ein Portfolio |
| W3 | Team-Kennzahlen Breite, Tiefe, Schwerpunkt | freiwillige Zusatzaufgabe nach F12 | wenig Aufwand, sobald Positionen in Metern vorliegen |

## Nicht-funktionale Anforderungen

| ID | Anforderung | Prüfung | Status | Beleg |
|---|---|---|---|---|
| N1 | **Laufzeit auf CPU:** ein 60-s-Clip läuft auf dem Laptop ohne GPU durch (über Nacht erlaubt) | gemessene Gesamtzeit im Bericht | teilweise | Zeit pro Bild gemessen (0004); Gesamtzeit eines Volllaufs steht erst im T7-Bericht |
| N2 | **Austauschbarkeit:** Detektor, Kamera-Schätzer hinter Ports; Schichten nur nach innen | Architekturtest | erfüllt | `tests/test_architecture.py` |
| N3 | **Datenschutz:** keine Rohvideos/Bilder/Namen im Git oder bei externen Diensten; Demo ohne erkennbare Personen | `.gitignore`, Checkliste | teilweise | `data/` nicht im Git; Demo-Regel und schriftliche Nutzungsrechte **offen** |
| N4 | **Reproduzierbarkeit:** Parameter aus Konfiguration, `schema_version` in Dateien, Versionen im Lauf festgehalten, gleicher Eingang gibt gleiches Ergebnis | Tests, Docker | teilweise | `tests/test_run_cli.py::test_config_file_changes_the_run_and_is_recorded_in_tracks_json`, `...::test_run_and_track_give_the_same_tracks_for_the_same_video`; Docker fehlt |
| N5 | **Ehrliches Messen:** Unbekannt bleibt `null`, Schwächen werden genannt | Tests, Bericht | erfüllt | `tests/test_camera_files.py`; Entscheidungsnotizen nennen Schwächen |

## Cut-Liste (was zuerst wegfällt, wenn die Zeit knapp wird)
1. F16 API mit Worker (ist ohnehin "später").
2. Zweites Spiel / zweiter Winkel für das Testset.
3. Minimap-**Video** (Heatmap-**Bild** bleibt).
4. Demo-GIF im README (Standbilder reichen).
5. Docker (CI bleibt, weil billig).

Nicht streichbar (Kern): T7-Bericht, Heatmap für einen Clip, README mit Grenzen, grüne Tests, der Entwickler kann den Code erklären.

W3 ist freiwillig und fällt **vor** allen Punkten oben weg.
