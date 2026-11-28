# Backlog (gepflegt vom Planer)

Stand: 2026-11-27. Grundlage: `docs/woche1-spezifikation.md` v1.6, Git-Stand bdcafcc (T5a, T5b1, T5c1 fertig; T5c2a als Nächstes, dann T5c2b, dann T5b2). Reihenfolge der Spezifikation: ... T4b -> **T5** -> T6 -> T7.

## Nächste Aufgabe

**T5c2a Neues Farbmerkmal "K3" für die Teamzuordnung (Sonnet)**

- **Status:** bereit.
- **Befund (Diagnose und Versuche Lead, 2026-11-26/27, Pipeline unverändert):** Nicht-Spieler besetzen Farbgruppen, das RGB-Median-Merkmal ist durch Rasen/Unschärfe verwaschen, es entstehen Mischgruppen. Testset H1 (1352 Boxen), gesamt in %: heute 66,1; Höhe bis 0,35: 72,3; zentraler Rumpf: 63,5; Lab: 76,9; adaptiver Rasen: 77,1; zentral+Rasen: 84,8; zentral+Lab: 81,7; **K3 (zentral+Lab+Rasen): 93,0**. Auswahlregel "am weitesten entfernte Gruppen" verworfen (60,1/63,0 %, mit K3 ohne Wirkung): **nicht einbauen**.
- **Ziel:** Der `ColorTeamClassifier` nutzt K3. Gruppierung und Zuordnungsregel bleiben unverändert. Der Rasen-Filter für Nicht-Spieler ist **nicht** Teil dieses Commits (T5c2b).
- **Definition K3:**
  1. Rumpf: Höhe `team_torso_top` bis `team_upper_body_fraction` der Box (0,18 bis 0,5), davon die mittleren `team_torso_width` (0,6) der Breite.
  2. Fußstreifen: x von `box.x - team_ground_strip_side*w` (0,5) bis `box.x + (1 + side)*w`, y von `box.y + team_ground_strip_top*h` (0,9) bis `box.y + team_ground_strip_bottom*h` (1,15), auf das Bild gekürzt.
  3. Liegen im Fußstreifen mindestens `team_min_pixels` grüne Pixel (bisherige HSV-Maske): Rasenfarbe = Median-Lab dieser Pixel; im Rumpf ist Rasen, was Abstand < `team_grass_lab_distance` (0,12) hat. Diese Maske **ersetzt** dann die HSV-Maske. Sonst gilt die HSV-Maske. `team_grass_lab_distance = 0` schaltet den adaptiven Rasen ab.
  4. Merkmal = Median der übrigen Pixel in Lab/100 (weniger als `team_min_pixels`: unbekannt).
  5. `team_min_cluster_distance` neu 0,15 (Lab-Skala; 0,10 gab dasselbe), `team_cluster_count` bleibt 4. Konfidenzformel und `team_min_box_*` unverändert.
- **Technische Entscheidungen (Planer):**
  - RGB nach Lab in reinem NumPy (sRGB, D65), kein OpenCV im Klassifikator, keine neue Abhängigkeit. Der Versuch nutzte `cv2.cvtColor` (float32, `COLOR_RGB2Lab`); kleine Abweichungen sind möglich.
  - `application/team_stage.crop_box` schneidet die Vereinigung aus Box und Fußstreifen aus (Ränder aus den Settings), auf das Bild gekürzt, Ursprung ganzzahlig und gerade, Kopie. Die Vorhersage auf dem Ausschnitt bleibt identisch zum Ganzbild (auch bei .5-Koordinaten und am Bildrand).
  - Neue Werte heißen `team_*`, stehen in `Settings` (mit Prüfung) und `default.toml` und sind damit Teil des Cache-Schlüssels. Klassifikatorname in `stage_params` ändern (z. B. `color-lab`).
  - `team_upper_body_fraction` bleibt (Unterkante, Standard 0,5), nichts wird umbenannt.
- **AK:**
  1. Tests (zuerst): Lab-Umrechnung an bekannten Farben (Weiß, Schwarz, Rot, Grün, mit Toleranz); seitlicher Rand der Box und Beine zählen nicht ins Merkmal; verwaschene Rasenfarbe außerhalb der HSV-Maske, aber nahe der Fußstreifenfarbe, wird verworfen; Rückfall auf HSV-Maske bei zu wenig Grün; Ausschnitt gleich Ganzbild; Parameter-Prüfung und Cache-Schlüssel. Bestehende Tests dürfen an neue Parameterwerte angepasst werden (begründen), Aussagen nicht abschwächen.
  2. `evaluate-teams` auf Testset H1: neu gegen Basislinie T5a und Versuch. Erwartung in % (Versuch / Basis): gesamt 93,0 / 66,1; team_a 97,2 / 84,4; team_b 94,9 / 66,9; Schiedsrichter 89,5 / 0; Torwart 36,8 / 10,5; unbekannt (Boxen) 5 / 75. Zusätzlich nah/fern und je Clip. Abweichung über 1 Punkt gesamt erklären; unter 90 % gesamt: Stopp.
  3. clip1 (run-005): Wechselrate und Spuren je Klasse berichten (Zwischenstand ohne Filter, ohne Vergleichswert aus dem Versuch; heute 45,2 %). Vorhandene Ergebnisdateien nicht überschreiben (Ausgabe nach `data/ergebnis/t5c2/`).
  4. `pytest` und `ruff check .` grün; Schichtentest unverändert.
- **Schichten/Dateien:** `domain/settings.py`, `application/team_stage.py`, `infrastructure/color_team_classifier.py` (Lab ggf. als eigenes kleines Modul), `infrastructure/default.toml`, Tests (`test_color_team_classifier.py`, `test_team_crop.py`, Parameter-Tests), `docs/architektur.md` falls nötig. Kein Tracker.
- **Sichtbares Ergebnis:** `team_report.md` mit Vergleichstabelle, Overlay-Bilder und Kontaktbögen unter `data/ergebnis/t5c2/`; neue Notiz `docs/entscheidungen/0012-teamzuordnung-t5c2.md` mit Variantentabelle, Empfindlichkeit in % (adaptive 0,06..0,22: 87,8..93,1; width 0,4..1,0: 89,6..93,4; top/bottom: 91,0..93,3; Gruppenzahl 5: 89,7; **Gruppenzahl 3: 45,6, also fragil**) und Vorbehalt (aus 8 Varianten auf demselben Testset gewählt, ein Spiel, eine Halbzeit, Werte geraten, A/B-Zuordnung je Clip anhand der Wahrheit).
- **Vorlage (außerhalb des Repos, flüchtig):** `versuch_merkmale.py` (Klasse `Feature`) und `pruefe_k3.py` im Scratchpad der Lead-Sitzung. Maßgeblich ist die Definition oben.
- **Modell:** Sonnet.

## Offene Nachbesserungen aus dem Review von T5b1

- `team_stage` importiert das private `_is_reusable` aus `tracking_stages.py`; es sollte öffentlich werden oder über ein Protocol laufen.
- Fehlende Stichproben bei zu kurzem Video werden still verschluckt; eine Warnung ergänzen.
- `load_teams` prüft die Struktur von `votes` nicht.
- Tests fehlen für eine leere Spurliste und für eine Stichprobe nur auf Bild 0.

## Rückfragen

Keine blockierende Frage offen.

- **Erst nach T5c2b stellen: Weiter zu T5b2, obwohl die Wechselrate hoch bleibt?** Versuchsstand clip1: 44,0 %, aber 0 Feldspieler stabil falsch; 14 Spuren gemischt (vermutlich Tracker-ID-Wechsel/Verdeckung). Optionen: (A, Empfehlung) T5b2 bauen und unsichere Spuren dünn zeichnen: Teamfarben werden sichtbar, Fehler bleiben erkennbar. (B) Zuerst Tracker-ID-Wechsel angehen: weniger gemischte Spuren möglich, T5b2/T6 verschieben sich, Erfolg ungewiss. Voraussetzung für A: Mannschaften in der Stichprobe getrennt.
- **Zurückgestellt, nicht blockierend (Lizenz): Embedding-Modell für Teamzuordnung.** Nur falls Farbmerkmale auf weiterem Material nicht reichen. Optionen dann: (A) bei Farbmerkmalen bleiben, (B) kleines frei lizenziertes Embedding-Modell (nur Apache/MIT), (C) Handkorrektur je Spur. Empfehlung dann: A, solange die Genauigkeit gut ist.

## Entscheidungen des Auftraggebers

- 2026-11-25, Frage 1 "Wie wird 'meine Mannschaft' festgehalten?": **Option A, erst nicht festhalten.** T5 liefert nur "Team A/B" je Spur; `match.json` Version 2 (`teams`, `own_team`) kommt, wenn Kennzahlen aus Sicht einer Mannschaft gebraucht werden.
- 2026-11-25, Stopp-Grund T5a (Trefferquote schlecht, ausgewertet): Auftraggeber entschied **"als Basislinie committen"**. Offene Verbesserung (Torwart/Schiedsrichter, dritte Farbgruppe) als Punkt in T5b oder später.

- 2026-11-25, Stopp-Grund T5b1 (45,2 % Spuren mit wechselnder Klasse): Auftraggeber wählte **"erst Ursache klären"**. Diagnose liegt vor; daraus T5c1 bis T5c3, T5b2 danach.
- 2026-11-27, T5c2: Nach Diagnose und Versuchen schlug der Lead vor, "die Kombination plus Rasen-Filter sauber mit Tests einzubauen"; der Auftraggeber rief daraufhin `/entwickeln` auf (so vom Lead berichtet). Der Rasen-Filter ist nur eine Vorstufe der Teamzuordnung; der Spielfeldfilter mit Kalibrierung bleibt Woche 2, diese Abgrenzung kennt der Auftraggeber.
- 2026-11-25, T5c1 (Mindesthöhe senkt Wechselrate, aber Mannschaften fallen zusammen): Auftraggeber entschied **"Filter committen, Standard 0"**. Weiter mit T5c2 (Gruppierung).

## Danach

1. **T5c2b Rasen-Filter vor der Teamgruppierung (Opus, weil mehr als 5 Dateien und neue `teams.json`-Version):**
   - Ziel: Spuren, deren Füße nicht auf Rasen stehen, stimmen nicht in die Gruppierung ein und bekommen Klasse `null`; die Spur selbst bleibt (Tracker und Spuren unverändert).
   - Regel: je Stichprobe Rasenanteil im Fußstreifen (Streifen wie T5c2a, HSV-Maske; weniger als 3 Pixelzeilen im Bild = `null`), je Spur Median der messbaren Werte; Wert < `team_ground_min_share` (0,5; 0 = aus) = ausgeschlossen; nicht messbar = behalten.
   - Aufbau: eigener Port `GroundCheck` in `application/`, Umsetzung in `infrastructure/` (später durch Kalibrierungs-Filter ersetzbar), Entscheidungsregel rein in `domain/teams.py`. `teams.json` Version 2 mit `ground_share` (oder `null`) und `off_field` je Spur; ausgeschlossen: `label` und Unsicherheit `null`, `samples` 0. Version 1 gilt als nicht wiederverwendbar (neu berechnen), unbekannte Versionen bleiben ein Fehler. `evaluate-teams` wendet dieselbe Regel je Box an (verworfen = unbekannt = falsch, Messregel unverändert) und nennt die Zahl verworfener Boxen.
   - AK: (1) Tests für Regel, Ausschluss aus der Gruppierung, "nicht messbar = behalten", Schalter 0, Datei-Version 2. (2) Testset H1 mit und ohne Filter: ohne = Stand T5c2a (die 93,0 % sind ohne Filter gemessen); verworfene echte Boxen etwa 0,7 %, mit Filter höchstens etwa 1 Punkt schlechter. (3) clip1 run-005 gegen Versuch: 23 von 73 Spuren ausgeschlossen, team_a 27, team_b 20, Schiedsrichter 3, `null` 23, Wechselrate 44,0 % (heute 45,2; je Klasse +-3 Spuren gelten als gleich, sonst erklären). (4) Kontaktbögen mit 4 Ausschnitten je Spur, alle Spuren mit Klasse und alle ausgeschlossenen angesehen, Urteil richtig / stabil falsch / Nicht-Spieler / gemischt; Vergleich: 34 richtig, 0 Feldspieler stabil falsch, 2 Torhüter in team_a, 14 gemischt; kein Feldspieler unter den ausgeschlossenen. (5) `pytest`, `ruff check .` grün.
   - Ergebnis: Tabellen und Bilder unter `data/ergebnis/t5c2/`, Notiz 0012 ergänzt (neue Basislinie), Systemkarte aktualisiert.
2. **T5b2 Teams im Lauf und Spuren in Teamfarbe (Sonnet):** `matchstats track` ruft nach `track_stage` die `team_stage` auf (`ColorTeamClassifier` und `GroundCheck`, gleiche Videoquelle). `stage_seconds` erhält `teams`; `summary.json` wird Version 4 mit `team_counts`, `team_null_count`, `track_class_change_share`, `teams_reused`. `render_tracks` bekommt optional ein `TeamsDoc`: Boxfarbe je Klasse (team_a blau, team_b rot, Torwart gelb, Schiedsrichter grau, `null` weiß; BGR-Konstanten; dünne Linie bei `null` oder Unsicherheit über 0,5), ID bleibt als Beschriftung; Kontaktbögen ebenso; ohne `TeamsDoc` unverändert. Dateien: `tracking_job.py`, `track_render.py`, `track_summary.py`, evtl. `cli.py` (Schalter `--no-teams`), Tests. AK: Lauf auf clip1 mit wiederverwendeten Erkennungen liefert `teams.json` und Video in Teamfarbe; 6 Kontaktbogen-Bilder (gute und schlechte) angesehen und notiert; zweiter Aufruf nutzt den Cache (`teams_reused` true); `pytest` und `ruff check .` grün. Vorher die Rückfrage zur Wechselrate stellen.
3. **T6 Ausgabe:** Annotiertes Video (Box, konstante ID, Teamfarbe aus T5b2) plus Datei mit allen Spuren, Felder Sichtbarkeit und Unsicherheit (Unsicherheit aus `teams.json` statt Platzhalter, sofern T5b2 sie liefert), Schema-Test. Dabei alten Befehl `matchstats run` auf den neuen Ablauf umstellen (Entwurf Punkt 6; Löschen nur auf ausdrückliche Anweisung). Volllauf auf clip1 darf über Nacht laufen.
4. **T7 Bericht und Entscheidung:** Kennzahlen T3 bis T5, Laufzeiten, 6 Beispielbilder, Entscheidungsnotiz (Detektor, Kacheln, N, Lizenz). Danach ist Woche 1 laut Spezifikation zu Ende; Planer meldet `fertig` und schlägt vor, `product-owner` oder Auftraggeber über Woche 2 entscheiden zu lassen.

Zurückgestellt, nicht eingeplant:

- **T5c3 (weitgehend durch T5c2a erledigt):** Lab, zentraler Rumpf und Rasen-Verwerfung sind gemessen und gehen in T5c2a ein; Gruppierung je Spur-Median und Gewicht großer Boxen werden nicht verfolgt. Rest: Torwart/Schiedsrichter-Ausreißerlogik (Torwart im Versuch nur 36,8 %, 2 Torhüter auf clip1 in team_a) und Empfindlichkeit bei der Gruppenzahl; an neuem Material prüfen.
- **Tracker-ID-Wechsel zwischen ähnlichen Personen:** vermutliche Ursache gemischter Spuren; Tracking-Stufe, Messung über die Kandidaten aus T4.
- **Spielfeld-Filter mit Kalibrierung:** Woche 2; ersetzt dann den `GroundCheck`.

## Erledigt

- T0 Vorbereitung: 3 Clips geschnitten, Label Studio und COCO festgelegt (Details im Spezifikationsstand; kein eigener Commit-Hash ermittelt).
- T1 `d3fce46`: Projektgerüst mit Schichtenarchitektur, CLI und Tests.
- T2 `d6fb7df`: Testset (Bilder ziehen, Label-Studio-Beschriftung, COCO-Lader) mit Tests und Doku.
- T3 `d341ff5`: Personen-Detektor hinter Port (RF-DETR, YOLO), Kachel-Variante, Messung mit Recall/Precision nah/fern.
- T3b `3fb9509`: Spiel-/Clip-/Lauf-Struktur mit Aufnahme-Profil, Halbzeit und Parameter-Schichtung.
- T4 `38f5ba3`, `f590e85`: Tracking in Stufen mit Stufen-Cache; ID-Wechsel-Kandidaten automatisch (Spezifikation v1.5).
- T4b `5871ee5`: Kamerabewegung schätzen und im Tracker ausgleichen (Spezifikation v1.6).
- T5a b803a8a: Teamzuordnung per Trikotfarbe auf beschrifteten Boxen, Befehl `evaluate-teams`. Basislinie Halbzeit 1: gesamt 66,1 % (nah 73,1 %, fern 59,2 %), team_a 84,4 %, team_b 66,9 %, Torwart 10,5 %, Schiedsrichter 0 %, 75 unbekannt; optimistisch (Zuordnung je Clip anhand der Wahrheit). Entscheidung `docs/entscheidungen/0009-teamzuordnung-t5a.md`.
- T5b1 5fe1565: Teams je Spur: Abstimmung über höchstens 8 gesehene Punkte, `teams.json` Version 1, Stufen-Cache, noch nicht an `track` angebunden. Handlauf clip1 (run-005): 73 Spuren, team_a 24, team_b 49, Torwart 0, Schiedsrichter 0, `null` 0; Anteil Spuren mit wechselnder Klasse 45,2 % (Stopp-Grund für T5b2 ausgelöst); 573 Stichproben, 14,6 s, Cache-Treffer 0,38 s. Entscheidung `docs/entscheidungen/0010-teams-je-spur-t5b1.md`.
- T5c1 bdcafcc: Abstimmungs-Mindesthöhe `team_vote_min_box_height`, Filter vor Stichprobe, Standard 0 (aus, Entscheidung des Auftraggebers 2026-11-25; geprüfter Wert 48 px). Messung (Backend-Engineer): Testset H1 nur Boxen ab 48 px: gesamt 71,6 % (Basis 66,1 %), team_a 81,7 % (84,4 %), team_b 79,1 % (66,9 %), Abdeckung 61,4 % (830 von 1352). clip1: Wechselrate 45,2 % -> 20,3 %, `null`-Spuren 0 -> 4, team_a/team_b 24/49 -> 52/17. **Kein Nachweis besserer Zuordnung:** Kontaktbogen 10 von 73 Spuren (3 stabil richtig, 3 stabil falsch = Nicht-Spieler, 4 wechselnd); beide Trikotfarben fallen bei team_a zusammen. Entscheidung `docs/entscheidungen/0011-teamzuordnung-t5c1.md`.

## Stopp-Gründe

- T5c2a: Testset H1 gesamt unter 90 % (Versuch 93,0 %): nicht übernehmen, Zahlen zeigen, Ursache klären (zuerst Lab-Umrechnung und Ausschnitt).
- T5c2b: Mannschaften in der Stichprobe nicht getrennt, mehr als 1 Feldspieler-Spur stabil falsch, ein Feldspieler vom Filter ausgeschlossen, oder Testset mit Filter mehr als 2 Punkte unter ohne Filter: nicht übernehmen, Zahlen und Beispiele zeigen, Auftraggeber entscheidet (Schwellen geraten).
- T5b2: Stopp, wenn die Mannschaften nicht getrennt sind (Stichprobe). Bei hoher Wechselrate vorher die Rückfrage oben stellen; eine niedrige Wechselrate allein zählt nicht als bestanden.
- T5c: Abdeckung (Anteil Spuren/Boxen mit Klasse != `null`) fällt unter etwa 60 %: melden, weil dann T6 zu wenig Teamfarben hat (Schwelle geraten; Versuch clip1: 50 von 73 = 68 %).

- T5a (erledigt, Auftraggeber entschied "als Basislinie committen"): Trefferquote deutlich schlecht (z. B. Torhüter oder Schiedsrichter kaum von einem Team trennbar, weil gleiche Trikotfarbe): anhalten, Beispielbilder zeigen, Auftraggeber entscheidet (andere Merkmale, Handkorrektur, Ergebnis als Basislinie akzeptieren). Spezifikation verlangt in Woche 1 keine Zielwerte, aber das Ergebnis muss bewertet werden.
- Beschriftete Klassen im Testset passen nicht zur Erwartung (z. B. fehlende Torhüter/Schiedsrichter-Boxen): Spezifikation T2 verlangt alle vier Klassen; Abweichung melden.
- Test oder `ruff` bleibt nach zwei Versuchen rot (Modellwechsel auf Opus empfehlen).
- Aufgabe würde Spezifikation oder Messregeln ändern oder ein neues Top-Level-Paket brauchen: Rückfrage statt Umsetzung.
