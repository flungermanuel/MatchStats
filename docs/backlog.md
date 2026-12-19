# Backlog und Fahrplan

Stand: 19.12.2026 (Leitfaden Schritt 03). Grundlage: `docs/projektumfang.md` (verbindlich), Project Brief, Spezifikation v1.6.
Rahmen: **5 h pro Woche** in **kürzeren Blöcken** (2 bis 3 Blöcke à 1,5 bis 2 h). Prüfungen in der **ersten Februarwoche**.
Alle Stundenangaben sind **Schätzungen**, keine Messungen.

## Meilensteine

| Meilenstein | Inhalt (prüfbar) | Ziel (geplant) |
|---|---|---|
| M0 Verstanden | Leitfaden 04 bis 06 erledigt: Aufbau und Datenformate in eigenen Worten erklärt | 03.01.2027 |
| M1 Bericht | T7: `docs/berichte/t7-bericht.md` mit Kennzahlen, Laufzeiten, 6 Beispielbildern, Entscheidungsnotiz | 10.01.2027 |
| M2 Heatmap | Für einen Clip: Kalibrierung, Positionen in Metern, Heatmap-Bild, Minimap-Video | 24.01.2027 |
| Prüfpunkt | Ehrlich prüfen: Reicht die Zeit für das MVP im Februar? Sonst kürzen (siehe Kürzungsreihenfolge) | 31.01.2027 |
| M3 MVP | README mit Demo, Bericht, Heatmap: vorzeigbar | 21.02.2027 |
| M4 Fertig | CI grün, `docker compose` startet die Pipeline, README mit Grenzen, Bewerbungsmaterial | 14.03.2027 |

## Wochenplan

Jede Woche hat 2 bis 3 Blöcke. Ein Block ist eine Aufgabe (A-Nummer unten). Was nicht fertig wird, rutscht in die Pufferzeit, nicht in die Nacht.

| Woche | Blöcke | Summe |
|---|---|---|
| KW 52 (21.–27.12.) | A1 Schritt 04 Architektur · A2 Schritt 05 Daten | ca. 4 h |
| KW 53 (28.12.–03.01.) | A3 Schritt 06 Arbeitsweise · A4 T7a Kennzahlen-Tabelle · Puffer | ca. 5 h |
| KW 1 (04.–10.01.) | A5 T7b Laufzeiten und Beispielbilder · A6 T7c Bericht und Entscheidungsnotiz | ca. 4 h |
| KW 2 (11.–17.01.) | A7 H1 Kalibrierung (Punkte klicken) · A8 H2 Umrechnung in Meter | ca. 4 h |
| KW 3 (18.–24.01.) | A9 H3 Heatmap-Bild · A10 H4 Minimap-Video | ca. 4 h |
| KW 4 (25.–31.01.) | A11 README-Entwurf · Puffer · Prüfpunkt | ca. 3 h |
| KW 5 (01.–07.02.) | **Prüfungswoche:** keine Pflichtaufgabe, nur Puffer | 0 bis 2 h |
| KW 6 (08.–14.02.) | A12 Demo-GIF und README fertig · A13 Schritt 08 Testen und Datenschutz | ca. 4 h |
| KW 7 (15.–21.02.) | A14 Team-Kennzahlen (freiwillig) oder Puffer · **M3 MVP** | ca. 3 h |
| KW 8 (22.–28.02.) | A15 CI (GitHub Actions) · A16 Dockerfile | ca. 4 h |
| KW 9 (01.–07.03.) | A17 `docker compose` · A18 Schritt 10 Dokumentation | ca. 4 h |
| KW 10 (08.–14.03.) | A19 Schritt 11 Bewerbung · Aufräumen · **M4 Fertig** | ca. 4 h |

Verfügbar in 12 Wochen bei 5 h: ca. 55 bis 60 h (Prüfungswoche weniger). Die Aufgaben brauchen geschätzt 32 bis 40 h, der Rest ist Puffer.

## Aufgaben

Jede Aufgabe: höchstens 1 bis 2 h, endet mit **Ergebnis zum Ansehen**, **Selbsttest** (Eintrag in `docs/demo.md`) und **Leseliste**.

| Nr. | Aufgabe | Ergebnis zum Ansehen | Selbsttest | h (Schätzung) |
|---|---|---|---|---|
| A1 | Leitfaden 04: Architektur erklären | Systemkarte `docs/architektur.md`, eigene Erklärung | Den Weg eines Videos durch die Schichten in 5 Sätzen erzählen | 2 |
| A2 | Leitfaden 05: Daten und Schnittstellen | Beispiel aus `tracks.json` und `teams.json` | Ein Feld in `tracks.json` zeigen und sagen, was `null` dort bedeutet | 2 |
| A3 | Leitfaden 06: Setup und Arbeitsweise | aufgeräumte Arbeitsregeln | `pytest` und `ruff check .` selbst ausführen, Ergebnis deuten | 1–2 |
| A4 | T7a: Kennzahlen T3 bis T5 als Tabelle sammeln (aus vorhandenen Berichten und Entscheidungsnotizen, nichts erfinden), `docs/demo.md` anlegen | Tabelle im Berichtsentwurf | Eine Zahl aus der Tabelle in ihrer Quelle wiederfinden | 2 |
| A5 | T7b: Laufzeiten je Stufe und 6 Beispielbilder (3 gut, 3 schlecht) | Bilder in `data/` (nicht im Git), Laufzeit-Tabelle | Ein schlechtes Beispiel ansehen und den Fehler benennen | 2 |
| A6 | T7c: Bericht fertig, Entscheidungsnotiz (Detektor, Kacheln, N, Lizenz) | `docs/berichte/t7-bericht.md`, Notiz in `docs/entscheidungen/` | Die Detektor-Entscheidung in 3 Sätzen begründen | 2 |
| A7 | H1: Kalibrierung: 4 oder mehr Punkte auf einem Schlüsselbild anklicken und speichern | Bild mit markierten Punkten, Kalibrierungsdatei | Punkte neu klicken: Datei ändert sich nachvollziehbar | 2 |
| A8 | H2: Spielerpositionen (Fußpunkt) in Meter umrechnen | Positionsdatei, Kontrollbild mit Gitter auf dem Spielfeld | Eine Ecke des Strafraums: liegt der berechnete Punkt nahe am Sollwert? | 2 |
| A9 | H3: Heatmap-Bild (deterministisch aus Daten) | PNG-Heatmap auf Spielfeld-Skizze | Zweimal rendern: Bilder sind gleich | 2 |
| A10 | H4: Minimap-Video (Punkte von oben in Teamfarbe) | Minimap-MP4 | Video ansehen: bewegen sich die Punkte plausibel? | 2 |
| A11 | README-Entwurf (Start, Ergebnis, Aufbau, Grenzen) | `README.md` | Nach README einen Lauf starten, ohne nachzufragen | 1–2 |
| A12 | Demo-GIF (nur Punkte von oben oder unkenntlich, Datenschutz) und README fertig | GIF im README | GIF zeigt keine erkennbaren Personen | 1–2 |
| A13 | Leitfaden 08: Teststrategie und Datenschutz-Checkliste | Checkliste | Einen Test in eigenen Worten erklären | 2 |
| A14 | Freiwillig 3b: Team-Breite, Tiefe, Schwerpunkt | Tabelle und Verlaufsbild | Wert für ein Bild von Hand grob nachrechnen | 2–3 |
| A15 | CI mit GitHub Actions (`pytest`, `ruff`) | grüner Haken auf GitHub | Absichtlich roten Test in einem Branch: CI wird rot | 2 |
| A16 | Dockerfile (CPU, ohne Modelle im Image) | Image baut | `docker build` selbst ausführen | 2 |
| A17 | `docker compose` startet die Pipeline auf einem Clip | Ergebnisordner aus dem Container | Ein Befehl, Ergebnis liegt in `data/` | 1–2 |
| A18 | Leitfaden 10: Dokumentation abschließen | fertiges README, aufgeräumtes `docs/` | Fremde Person (oder du in 2 Wochen) startet das Projekt | 2 |
| A19 | Leitfaden 11: Bewerbung | Case Study, Lebenslaufzeile, Interviewfragen | Projekt in 2 Minuten frei erklären | 2 |

## Kürzungsreihenfolge (wenn die Zeit knapp wird)

Aus Schritt 02, in dieser Reihenfolge weglassen: A14 Team-Kennzahlen → API (ohnehin "später entscheiden") → zweites Spiel → A10 Minimap-Video → Demo-GIF in A12 → Docker (A16, A17).

## Risiken

| Risiko | Wahrscheinlichkeit | Folge | Gegenmaßnahme | betrifft |
|---|---|---|---|---|
| Zeit reicht nicht (Feiertage, Prüfungen) | mittel | MVP rutscht nach hinten | Puffer in KW 53, 4, 5, 7; Prüfpunkt 31.01.; Kürzungsreihenfolge | M3 |
| Draufsicht bei schwenkender, zoomender Kamera ungenau | hoch | Heatmap verzerrt | in A8 zuerst kurzen Abschnitt mit ruhiger Kamera nehmen; Kontrollbild mit Gitter; Grenze im Bericht nennen | M2 |
| KI baut schneller, als ich verstehe | mittel | Ziel "Code erklären können" verfehlt | Leseliste je Aufgabe; nächste Aufgabe erst nach beantworteten Leitfragen | alle |
| Demo zeigt erkennbare Personen | mittel | Datenschutzproblem | nur Punkte von oben oder unkenntlich; Bilder nie ins Git | M3 |
| Kennzahlen für den Bericht fehlen oder sind nicht nachvollziehbar | niedrig | Bericht dünn | nur vorhandene Zahlen mit Quelle, sonst "unbekannt" oder neu messen | M1 |
| Docker auf Windows ohne GPU macht Ärger (Größe, torch) | mittel | M4 später | CPU-Image, Modelle nicht ins Image; steht am Ende der Kürzungsreihenfolge | M4 |
| Automatische Kalibrierung lockt (gestrichen) | niedrig | Zeitfresser | bleibt gestrichen; höchstens Spike nach M3 | M2 |

## Wochenrhythmus (Vorschlag)

- **2 bis 3 Blöcke pro Woche à 1,5 bis 2 h**, zum Beispiel ein Block unter der Woche und ein bis zwei am Wochenende.
- **Ein Block = eine Aufgabe** mit eigenem Ergebnis. Am Blockende: Ergebnis ansehen, Selbsttest, Commit oder ehrlicher Zwischenstand in diesem Backlog.
- **Blockanfang:** neue Sitzung, diese Datei lesen, Aufgabe nennen. Nicht mehrere Aufgaben in einer Sitzung stapeln.
- **Sonntags 10 Minuten:** Wochenplan prüfen, rutscht etwas, Puffer verwenden oder kürzen.

## Offene Nachbesserungen

Die Liste im Archiv unten ist **eingefroren** (Teamzuordnung und Tracking nicht weiter ausbauen). Ein Punkt wird nur angefasst, wenn Bericht, Heatmap oder README ihn brauchen, zum Beispiel: Traceback bei falschem Konfigurationstyp (stört im README-Start), `--run` ignoriert `--config`.

## Archiv (Stand bis T6, 28.11.2026)

### Offene Nachbesserungen aus Reviews (nicht eingeplant)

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

### Rückfragen

Keine blockierende Frage offen.

- **Zurückgestellt, nicht blockierend (Lizenz): Embedding-Modell für Teamzuordnung.** Nur falls Farbmerkmale auf weiterem Material nicht reichen. Optionen dann: (A) bei Farbmerkmalen bleiben, (B) kleines frei lizenziertes Embedding-Modell (nur Apache/MIT), (C) Handkorrektur je Spur. Empfehlung dann: A, solange die Genauigkeit gut ist.

### Entscheidungen des Auftraggebers

- 2026-11-25, Frage 1 "Wie wird 'meine Mannschaft' festgehalten?": **Option A, erst nicht festhalten.** T5 liefert nur "Team A/B" je Spur; `match.json` Version 2 (`teams`, `own_team`) kommt, wenn Kennzahlen aus Sicht einer Mannschaft gebraucht werden.
- 2026-11-25, Stopp-Grund T5a (Trefferquote schlecht, ausgewertet): Auftraggeber entschied **"als Basislinie committen"**. Offene Verbesserung (Torwart/Schiedsrichter, dritte Farbgruppe) als Punkt in T5b oder später.

- 2026-11-25, Stopp-Grund T5b1 (45,2 % Spuren mit wechselnder Klasse): Auftraggeber wählte **"erst Ursache klären"**. Diagnose liegt vor; daraus T5c1 bis T5c3, T5b2 danach.
- 2026-11-27, T5c2: Nach Diagnose und Versuchen schlug der Lead vor, "die Kombination plus Rasen-Filter sauber mit Tests einzubauen"; der Auftraggeber rief daraufhin `/entwickeln` auf (so vom Lead berichtet). Der Rasen-Filter ist nur eine Vorstufe der Teamzuordnung; der Spielfeldfilter mit Kalibrierung bleibt Woche 2, diese Abgrenzung kennt der Auftraggeber.
- 2026-11-25, T5c1 (Mindesthöhe senkt Wechselrate, aber Mannschaften fallen zusammen): Auftraggeber entschied **"Filter committen, Standard 0"**. Weiter mit T5c2 (Gruppierung).
- 2026-11-28, Wechselrate vor T5b2 (clip1 46,0 %, 23 von 50; Sichtprüfung 34 richtig, 14 gemischt, 2 Torhüter in team_a): Auftraggeber entschied **"Ja, T5b2 jetzt"** (Option A: Teamfarben ins Video, Spuren mit Unsicherheit über 0,5 dünn zeichnen).

- 2026-11-28, Rückfrage R1 "Was kommt als Nächstes?": Auftraggeber entschied **"T6 Ausgabe"**.
- 2026-11-28, Plan T6 bestätigt (**"Ja, alles A"**): (1) `uncertainty` je Messpunkt in `tracks.json` bleibt `null` (Platzhalter), die Team-Unsicherheit bleibt in `teams.json`. (2) Rahmen dünn, sobald bei der Teamwahl eine Stimme abweicht (R2-A). (3) `matchstats run <video> --out <ordner>` führt den echten Ablauf aus, der Platzhalter-Code wird gelöscht; das Löschen ist damit erlaubt (R3-A).

### Danach

Nach T7 ist Woche 1 laut Spezifikation zu Ende; Planer meldet `fertig` und schlägt vor, `product-owner` oder Auftraggeber über Woche 2 entscheiden zu lassen.

Zurückgestellt, nicht eingeplant:

- **T5c3 (weitgehend durch T5c2a erledigt):** Lab, zentraler Rumpf und Rasen-Verwerfung sind gemessen und mit T5c2a umgesetzt; Gruppierung je Spur-Median und Gewicht großer Boxen werden nicht verfolgt. Rest: Torwart/Schiedsrichter-Ausreißerlogik (Torwart im Versuch nur 36,8 %, 2 Torhüter auf clip1 in team_a) und Empfindlichkeit bei der Gruppenzahl; an neuem Material prüfen.
- **Tracker-ID-Wechsel zwischen ähnlichen Personen:** vermutliche Ursache gemischter Spuren; Tracking-Stufe, Messung über die Kandidaten aus T4.
- **Spielfeld-Filter mit Kalibrierung:** Woche 2; ersetzt dann den `GroundCheck`.

### Erledigt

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
- T5b2 22bf08a: Teams im Lauf und Spuren in Teamfarbe. `pytest` 889 grün, 1 übersprungen; ruff grün; Review freigegeben. clip1 run-005: A 26, B 21, Torwart 0, Schiedsrichter 3, `null` 0, `off_field` 23, Wechselrate 46,0 %, Teams 8,8 s, Darstellung ca. 85 s. Sichtprüfung Lead (6 Kontaktbögen, grob): gut: meiste weiße Spieler blau, dunkle rot, Linienrichter grau, kein Magenta auf Spielern. Schlecht: weiße Spieler rot (Spur 7, 12, 22), Schiedsrichter Spur 6 blau (dünn) und Spur 36 rot dick, Torwart Spur 55 blau dick, Spur 61 und 1 blau auf dunklem Spieler (ID-Wechsel vermutet), einige Spieler ohne Rahmen; von 23 gemischten Spuren nur 1 dünn, dicke Teamfarbe ist also nicht verlässlich.
- T6 Ausgabe (Commit mit diesem Eintrag): `matchstats run <video> --out <ordner>` führt den echten Ablauf aus, Schema-Test für `tracks.json`, dünne Rahmen bei jeder abweichenden Teamstimme. Handlauf `data/ergebnis/t6_clip1`: rund 9,7 min für 60 s Video, 73 Spuren, feldgleich zu run-005; 23 von 50 Spuren mit Klasse dünn. Entscheidung `docs/entscheidungen/0014-ausgabe-t6.md`.
- Review T6, offen: falscher Typ in der Konfiguration oder Fehler aus torch geben einen Traceback; `UNCERTAIN_ABOVE` ist keine Konfiguration; kein Test für einen erfolgreichen `python -m`-Lauf.

### Stopp-Gründe

- T5a (erledigt, Auftraggeber entschied "als Basislinie committen"): Trefferquote deutlich schlecht (z. B. Torhüter oder Schiedsrichter kaum von einem Team trennbar, weil gleiche Trikotfarbe): anhalten, Beispielbilder zeigen, Auftraggeber entscheidet (andere Merkmale, Handkorrektur, Ergebnis als Basislinie akzeptieren). Spezifikation verlangt in Woche 1 keine Zielwerte, aber das Ergebnis muss bewertet werden.
- Beschriftete Klassen im Testset passen nicht zur Erwartung (z. B. fehlende Torhüter/Schiedsrichter-Boxen): Spezifikation T2 verlangt alle vier Klassen; Abweichung melden.
- Test oder `ruff` bleibt nach zwei Versuchen rot (Modellwechsel auf Opus empfehlen).
- Aufgabe würde Spezifikation oder Messregeln ändern oder ein neues Top-Level-Paket brauchen: Rückfrage statt Umsetzung.
