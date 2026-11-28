# Backlog (gepflegt vom Planer)

Stand: 2026-11-28. Grundlage: `docs/woche1-spezifikation.md` v1.6, Git-Stand 7a3628b plus T5b2 (Commit folgt); T5 umgesetzt, laut Spezifikation folgt T6. Reihenfolge der Spezifikation: ... T4b -> **T5** -> T6 -> T7.

## Nächste Aufgabe

Noch keine Aufgabe bereit. Die Entwicklungsschleife hält nach T5b2 an (Grenze 3 Aufgaben).

- **Status:** wartet auf Antwort. Laut Spezifikation folgt **T6 Ausgabe** (Entwurf unter "Danach"); erst nach den Rückfragen als `bereit` festlegen.

## Offene Nachbesserungen aus Reviews (nicht eingeplant)

- `team_stage` importiert das private `_is_reusable` aus `tracking_stages.py`; es sollte öffentlich werden oder über ein Protocol laufen.
- Fehlende Stichproben bei zu kurzem Video werden still verschluckt; eine Warnung ergänzen.
- `load_teams` prüft die Struktur von `votes` nicht.
- `ruff format --check` bemängelt `docs/entwuerfe/t4-schnittstellen.md` (aus dem Review T5c2a).
- Der Fußstreifen hat keine Mindestbreite (Review T5c2b).
- nan/inf wird bei Parametern ohne `team_`-Präfix nicht abgelehnt (Review T5c2b).
- Tests fehlen für eine leere Spurliste und für eine Stichprobe nur auf Bild 0.
- Review T5b2: Bei `--run` lässt ein Fehler in Teamstufe oder Darstellung eine neue `tracks.json` neben alter `summary.json` stehen.
- Review T5b2: Ausgabezeile in `cli.py` ohne Test, Wechselrate wird nicht ausgegeben ("None" bei Wiederverwendung ist behoben).
- Review T5b2: Farben in `tracks.mp4` nur indirekt getestet; graue Rahmen sind kontrastarm.
- Review T5b2: `--run` ignoriert `--config`; neue Standardwerte wirken still auf alte Läufe.
- Review T5b2: von Hand veränderte `teams.json` führt zu `KeyError`; der Cache erkennt Codeänderungen nur über `NAME`.

## Rückfragen

Offen, vor der nächsten Aufgabe (Empfehlung jeweils zuerst):

- **R1 Was kommt als Nächstes?** (A) T6 wie in der Spezifikation: Woche 1 wird fertig, die Teamfehler bleiben und werden in T7 benannt. (B) Zuerst Tracker-ID-Wechsel untersuchen: eventuell weniger gemischte Spuren, Ursache und Erfolg nicht belegt, T6/T7 verschieben sich. (C) Zuerst Torwart/Schiedsrichter-Zuordnung verbessern: weniger dick falsche Rahmen möglich, nur an einem Spiel prüfbar, T6/T7 verschieben sich.
- **R2 Wann wird ein Rahmen dünn (unsicher)?** Heute Unsicherheit über 0,5; von 23 gemischten Spuren ist nur 1 dünn. (A) Sobald eine Stimme abweicht: alle gemischten dünn (23 von 50), stabil falsche bleiben dick. (B) Über 0,25: weniger dünne Rahmen als A, Anzahl noch nicht gemessen, Wert geraten. (C) Bei 0,5 lassen: nichts zu tun, dick heißt weiterhin nicht verlässlich.
- **R3 Alter Befehl `matchstats run` in T6?** (A) Auf den neuen Ablauf umstellen und alten Code löschen: nur ein Weg, Löschen braucht deine Zustimmung. (B) Unverändert lassen: nichts geht verloren, zwei Wege bleiben nebeneinander.

- **Zurückgestellt, nicht blockierend (Lizenz): Embedding-Modell für Teamzuordnung.** Nur falls Farbmerkmale auf weiterem Material nicht reichen. Optionen dann: (A) bei Farbmerkmalen bleiben, (B) kleines frei lizenziertes Embedding-Modell (nur Apache/MIT), (C) Handkorrektur je Spur. Empfehlung dann: A, solange die Genauigkeit gut ist.

## Entscheidungen des Auftraggebers

- 2026-11-25, Frage 1 "Wie wird 'meine Mannschaft' festgehalten?": **Option A, erst nicht festhalten.** T5 liefert nur "Team A/B" je Spur; `match.json` Version 2 (`teams`, `own_team`) kommt, wenn Kennzahlen aus Sicht einer Mannschaft gebraucht werden.
- 2026-11-25, Stopp-Grund T5a (Trefferquote schlecht, ausgewertet): Auftraggeber entschied **"als Basislinie committen"**. Offene Verbesserung (Torwart/Schiedsrichter, dritte Farbgruppe) als Punkt in T5b oder später.

- 2026-11-25, Stopp-Grund T5b1 (45,2 % Spuren mit wechselnder Klasse): Auftraggeber wählte **"erst Ursache klären"**. Diagnose liegt vor; daraus T5c1 bis T5c3, T5b2 danach.
- 2026-11-27, T5c2: Nach Diagnose und Versuchen schlug der Lead vor, "die Kombination plus Rasen-Filter sauber mit Tests einzubauen"; der Auftraggeber rief daraufhin `/entwickeln` auf (so vom Lead berichtet). Der Rasen-Filter ist nur eine Vorstufe der Teamzuordnung; der Spielfeldfilter mit Kalibrierung bleibt Woche 2, diese Abgrenzung kennt der Auftraggeber.
- 2026-11-25, T5c1 (Mindesthöhe senkt Wechselrate, aber Mannschaften fallen zusammen): Auftraggeber entschied **"Filter committen, Standard 0"**. Weiter mit T5c2 (Gruppierung).
- 2026-11-28, Wechselrate vor T5b2 (clip1 46,0 %, 23 von 50; Sichtprüfung 34 richtig, 14 gemischt, 2 Torhüter in team_a): Auftraggeber entschied **"Ja, T5b2 jetzt"** (Option A: Teamfarben ins Video, Spuren mit Unsicherheit über 0,5 dünn zeichnen).

## Danach

1. **T6 Ausgabe:** Annotiertes Video (Box, konstante ID, Teamfarbe aus T5b2) plus Datei mit allen Spuren, Felder Sichtbarkeit und Unsicherheit (Unsicherheit aus `teams.json` statt Platzhalter, sofern T5b2 sie liefert), Schema-Test. Umgang mit dem alten Befehl `matchstats run` siehe Rückfrage R3. Volllauf auf clip1 darf über Nacht laufen.
2. **T7 Bericht und Entscheidung:** Kennzahlen T3 bis T5, Laufzeiten, 6 Beispielbilder, Entscheidungsnotiz (Detektor, Kacheln, N, Lizenz). Danach ist Woche 1 laut Spezifikation zu Ende; Planer meldet `fertig` und schlägt vor, `product-owner` oder Auftraggeber über Woche 2 entscheiden zu lassen.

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
- T5c2b 7a3628b: Rasen-Filter vor der Teamgruppierung (`teams.json` Version 2). Testset H1 mit Filter 92,5 % (ohne 93,0), 10 echte Boxen verworfen. clip1: team_a 26, team_b 21, Torwart 0, Schiedsrichter 3, `null` 23 (`off_field`), Wechselrate 46,0 % (23 von 50; ohne Filter 39 von 73). Sichtprüfung Lead: 23 ausgeschlossene alle Nicht-Spieler; 50 mit Klasse: 34 richtig, 0 Feldspieler stabil falsch, 2 Torhüter in team_a, 14 gemischt. Entscheidung `docs/entscheidungen/0013-rasenfilter-t5c2b.md`.
- T5b2 (Commit folgt direkt nach dieser Änderung): Teams im Lauf und Spuren in Teamfarbe. `pytest` 889 grün, 1 übersprungen; ruff grün; Review freigegeben. clip1 run-005: A 26, B 21, Torwart 0, Schiedsrichter 3, `null` 0, `off_field` 23, Wechselrate 46,0 %, Teams 8,8 s, Darstellung ca. 85 s. Sichtprüfung Lead (6 Kontaktbögen, grob): gut: meiste weiße Spieler blau, dunkle rot, Linienrichter grau, kein Magenta auf Spielern. Schlecht: weiße Spieler rot (Spur 7, 12, 22), Schiedsrichter Spur 6 blau (dünn) und Spur 36 rot dick, Torwart Spur 55 blau dick, Spur 61 und 1 blau auf dunklem Spieler (ID-Wechsel vermutet), einige Spieler ohne Rahmen; von 23 gemischten Spuren nur 1 dünn, dicke Teamfarbe ist also nicht verlässlich.

## Stopp-Gründe

- T5a (erledigt, Auftraggeber entschied "als Basislinie committen"): Trefferquote deutlich schlecht (z. B. Torhüter oder Schiedsrichter kaum von einem Team trennbar, weil gleiche Trikotfarbe): anhalten, Beispielbilder zeigen, Auftraggeber entscheidet (andere Merkmale, Handkorrektur, Ergebnis als Basislinie akzeptieren). Spezifikation verlangt in Woche 1 keine Zielwerte, aber das Ergebnis muss bewertet werden.
- Beschriftete Klassen im Testset passen nicht zur Erwartung (z. B. fehlende Torhüter/Schiedsrichter-Boxen): Spezifikation T2 verlangt alle vier Klassen; Abweichung melden.
- Test oder `ruff` bleibt nach zwei Versuchen rot (Modellwechsel auf Opus empfehlen).
- Aufgabe würde Spezifikation oder Messregeln ändern oder ein neues Top-Level-Paket brauchen: Rückfrage statt Umsetzung.
