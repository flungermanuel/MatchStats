# Backlog (gepflegt vom Planer)

Stand: 2026-11-28. Grundlage: `docs/woche1-spezifikation.md` v1.6, Git-Stand 321c10b (T5a, T5b1, T5c1, T5c2a fertig; T5c2b als Nächstes, dann T5b2). Reihenfolge der Spezifikation: ... T4b -> **T5** -> T6 -> T7.

## Nächste Aufgabe

**T5c2b Rasen-Filter vor der Teamgruppierung (Opus)**

- **Status:** bereit. Schleife nach T5c2a angehalten: vor dem Start mit `/model` auf Opus wechseln, danach zurück auf Sonnet.
- Ziel: Spuren, deren Füße nicht auf Rasen stehen, stimmen nicht in die Gruppierung ein und bekommen Klasse `null`; die Spur selbst bleibt (Tracker und Spuren unverändert).
- Regel: je Stichprobe Rasenanteil im Fußstreifen (Streifen wie T5c2a, HSV-Maske; weniger als 3 Pixelzeilen im Bild = `null`), je Spur Median der messbaren Werte; Wert < `team_ground_min_share` (0,5; 0 = aus) = ausgeschlossen; nicht messbar = behalten.
- Aufbau: eigener Port `GroundCheck` in `application/`, Umsetzung in `infrastructure/` (später durch Kalibrierungs-Filter ersetzbar), Entscheidungsregel rein in `domain/teams.py`. `teams.json` Version 2 mit `ground_share` (oder `null`) und `off_field` je Spur; ausgeschlossen: `label` und Unsicherheit `null`, `samples` 0. Version 1 gilt als nicht wiederverwendbar (neu berechnen), unbekannte Versionen bleiben ein Fehler. `evaluate-teams` wendet dieselbe Regel je Box an (verworfen = unbekannt = falsch, Messregel unverändert) und nennt die Zahl verworfener Boxen.
- AK: (1) Tests für Regel, Ausschluss aus der Gruppierung, "nicht messbar = behalten", Schalter 0, Datei-Version 2. (2) Testset H1 mit und ohne Filter: ohne = Stand T5c2a (gesamt 93,0 %, ohne Filter gemessen); verworfene echte Boxen etwa 0,7 %, mit Filter höchstens etwa 1 Punkt schlechter. (3) clip1 run-005, Ausgangsstand T5c2a ohne Filter (team_a 30, team_b 23, Torwart 9, Schiedsrichter 11, `null` 0, Wechselrate 53,4 %), Vergleich mit Filter gegen Versuch: 23 von 73 Spuren ausgeschlossen, team_a 27, team_b 20, Schiedsrichter 3, `null` 23, Wechselrate 44,0 % (je Klasse +-3 Spuren gelten als gleich, sonst erklären). (4) Kontaktbögen mit 4 Ausschnitten je Spur, alle Spuren mit Klasse und alle ausgeschlossenen angesehen, Urteil richtig / stabil falsch / Nicht-Spieler / gemischt; Vergleich: 34 richtig, 0 Feldspieler stabil falsch, 2 Torhüter in team_a, 14 gemischt; kein Feldspieler unter den ausgeschlossenen. (5) `pytest`, `ruff check .` grün.
- Ergebnis: Tabellen und Bilder unter `data/ergebnis/t5c2b_h1/` und `data/ergebnis/t5c2b_clip1/` (Stände von T5c2a nicht überschreiben), Notiz `docs/entscheidungen/0012-teamzuordnung-t5c2a.md` ergänzt (neue Basislinie), Systemkarte aktualisiert.
- **Schichten/Dateien:** `domain/teams.py` (Regel, Datei-Version 2), `domain/settings.py`, `domain/team_regions.py` (Fußstreifen wiederverwenden), `application/` (Port `GroundCheck`, `team_stage.py`, Auswertung für `evaluate-teams`), `infrastructure/` (Umsetzung, `teams.json` lesen/schreiben, `default.toml`), `cli.py` nur zum Verdrahten, Tests zuerst, `docs/architektur.md`. Kein Tracker.
- **Kleinigkeiten aus dem Review T5c2a, im selben Commit:** nan/inf bei den `team_*`-Parametern ablehnen (mit Test); veralteten Testnamen `test_grass_in_box_margin_does_not_change_result` passend umbenennen (Aussage nicht abschwächen); veraltete Kommentare in `default.toml` und `settings.py` berichtigen.
- **Modell:** Opus (mehr als 5 Dateien, neue `teams.json`-Version).

## Offene Nachbesserungen aus Reviews (nicht eingeplant)

- `team_stage` importiert das private `_is_reusable` aus `tracking_stages.py`; es sollte öffentlich werden oder über ein Protocol laufen.
- Fehlende Stichproben bei zu kurzem Video werden still verschluckt; eine Warnung ergänzen.
- `load_teams` prüft die Struktur von `votes` nicht.
- `ruff format --check` bemängelt `docs/entwuerfe/t4-schnittstellen.md` (aus dem Review T5c2a).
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

1. **T5b2 Teams im Lauf und Spuren in Teamfarbe (Sonnet):** `matchstats track` ruft nach `track_stage` die `team_stage` auf (`ColorTeamClassifier` und `GroundCheck`, gleiche Videoquelle; Klassifikatorname aus `ColorTeamClassifier.NAME`). `stage_seconds` erhält `teams`; `summary.json` wird Version 4 mit `team_counts`, `team_null_count`, `track_class_change_share`, `teams_reused`. `render_tracks` bekommt optional ein `TeamsDoc`: Boxfarbe je Klasse (team_a blau, team_b rot, Torwart gelb, Schiedsrichter grau, `null` weiß; BGR-Konstanten; dünne Linie bei `null` oder Unsicherheit über 0,5), ID bleibt als Beschriftung; Kontaktbögen ebenso; ohne `TeamsDoc` unverändert. Dateien: `tracking_job.py`, `track_render.py`, `track_summary.py`, evtl. `cli.py` (Schalter `--no-teams`), Tests. AK: Lauf auf clip1 mit wiederverwendeten Erkennungen liefert `teams.json` und Video in Teamfarbe; 6 Kontaktbogen-Bilder (gute und schlechte) angesehen und notiert; zweiter Aufruf nutzt den Cache (`teams_reused` true); `pytest` und `ruff check .` grün. Vorher die Rückfrage zur Wechselrate stellen.
2. **T6 Ausgabe:** Annotiertes Video (Box, konstante ID, Teamfarbe aus T5b2) plus Datei mit allen Spuren, Felder Sichtbarkeit und Unsicherheit (Unsicherheit aus `teams.json` statt Platzhalter, sofern T5b2 sie liefert), Schema-Test. Dabei alten Befehl `matchstats run` auf den neuen Ablauf umstellen (Entwurf Punkt 6; Löschen nur auf ausdrückliche Anweisung). Volllauf auf clip1 darf über Nacht laufen.
3. **T7 Bericht und Entscheidung:** Kennzahlen T3 bis T5, Laufzeiten, 6 Beispielbilder, Entscheidungsnotiz (Detektor, Kacheln, N, Lizenz). Danach ist Woche 1 laut Spezifikation zu Ende; Planer meldet `fertig` und schlägt vor, `product-owner` oder Auftraggeber über Woche 2 entscheiden zu lassen.

Zurückgestellt, nicht eingeplant:

- **T5c3 (weitgehend durch T5c2a erledigt):** Lab, zentraler Rumpf und Rasen-Verwerfung sind gemessen und mit T5c2a umgesetzt; Gruppierung je Spur-Median und Gewicht großer Boxen werden nicht verfolgt. Rest: Torwart/Schiedsrichter-Ausreißerlogik (Torwart im Versuch nur 36,8 %, 2 Torhüter auf clip1 in team_a) und Empfindlichkeit bei der Gruppenzahl; an neuem Material prüfen.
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
- T5c2a 321c10b: Farbmerkmal K3 (`color-lab`). Testset H1 gesamt 93,0 % (Basis 66,1 %), team_a 97,2, team_b 94,9, Torwart 36,8, Schiedsrichter 89,5, unbekannt 5; je Clip 90,1/94,8/93,9. clip1 ohne Rasen-Filter: team_a 30, team_b 23, Torwart 9, Schiedsrichter 11, `null` 0, Wechselrate 53,4 % (vorher 45,2; Zwischenstand). Vorbehalte in `docs/entscheidungen/0012-teamzuordnung-t5c2a.md`. Dazu 4a55c47: Importreihenfolge in Tests für ruff korrigiert.

## Stopp-Gründe

- T5c2b: Mannschaften in der Stichprobe nicht getrennt, mehr als 1 Feldspieler-Spur stabil falsch, ein Feldspieler vom Filter ausgeschlossen, oder Testset mit Filter mehr als 2 Punkte unter ohne Filter: nicht übernehmen, Zahlen und Beispiele zeigen, Auftraggeber entscheidet (Schwellen geraten).
- T5b2: Stopp, wenn die Mannschaften nicht getrennt sind (Stichprobe). Bei hoher Wechselrate vorher die Rückfrage oben stellen; eine niedrige Wechselrate allein zählt nicht als bestanden.
- T5c: Abdeckung (Anteil Spuren/Boxen mit Klasse != `null`) fällt unter etwa 60 %: melden, weil dann T6 zu wenig Teamfarben hat (Schwelle geraten; Versuch clip1: 50 von 73 = 68 %).

- T5a (erledigt, Auftraggeber entschied "als Basislinie committen"): Trefferquote deutlich schlecht (z. B. Torhüter oder Schiedsrichter kaum von einem Team trennbar, weil gleiche Trikotfarbe): anhalten, Beispielbilder zeigen, Auftraggeber entscheidet (andere Merkmale, Handkorrektur, Ergebnis als Basislinie akzeptieren). Spezifikation verlangt in Woche 1 keine Zielwerte, aber das Ergebnis muss bewertet werden.
- Beschriftete Klassen im Testset passen nicht zur Erwartung (z. B. fehlende Torhüter/Schiedsrichter-Boxen): Spezifikation T2 verlangt alle vier Klassen; Abweichung melden.
- Test oder `ruff` bleibt nach zwei Versuchen rot (Modellwechsel auf Opus empfehlen).
- Aufgabe würde Spezifikation oder Messregeln ändern oder ein neues Top-Level-Paket brauchen: Rückfrage statt Umsetzung.
