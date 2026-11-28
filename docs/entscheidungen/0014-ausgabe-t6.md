# 0014: Ausgabe eines Einzelvideos (`matchstats run`, T6)

Datum: 2026-11-28. Baut auf 0006 (Tracking in Stufen), 0010 (Teams je Spur) und der Teamstufe im `track`-Lauf (T5b2) auf.

**Status:** Umgesetzt. Die Freigabe durch den Auftraggeber fehlt im Repo: **unklar**.

## Was
- `matchstats run <video> --out <ordner> [--config] [--no-render]` führt denselben Ablauf wie `track` aus: Erkennung, Kamera, Tracking, Teams, Darstellung, `summary.json` (v4). Der Code ist geteilt: `run_video_job` und `run_track_job` rufen dasselbe `_run_stages` auf (`infrastructure/tracking_job.py`).
- **Ohne Bibliothek:** kein Clip, kein `clip.json`, kein `run.json`. Das Aufnahme-Profil ist `unbekannt`, damit gilt der Kameraausgleich (an). `--config` schaltet ihn nicht ab.
- **Kein Stufen-Cache:** Der Ausgabeordner muss neu oder leer von Ergebnissen sein.
- **Abbruch bei belegtem Ordner:** Enthält der Ordner schon Ergebnisdateien, bricht `run` mit Exit 2 ab und ändert nichts. Eine Ordnerprüfung über Videoprüfsumme wurde verworfen.
- **`application/pipeline.py` gelöscht:** Der leere Platzhalter aus T1 ist entfernt; `run` nutzt jetzt den echten Ablauf.
- **`tracks.json` bleibt Version 2.** Ein Schema-Test in `tests/test_run_cli.py` hält das fest.
- **`uncertainty` bleibt `null`.** Ein Wert aus dem Erkennungsscore oder aus der Teamunsicherheit wurde verworfen.
- **Rahmen dünn:** Ein Rahmen ist dünn, sobald eine Teamstimme abweicht (`UNCERTAIN_ABOVE` 0,0 in `track_render.py`).

## Warum
- Ein Einzelvideo soll ohne Bibliothek ein vollständiges Ergebnis liefern. Eine zweite Kopie des Ablaufs würde beim Ändern auseinanderlaufen; deshalb ein gemeinsamer Ablauf.
- Der Abbruch bei belegtem Ordner schützt vorhandene Ergebnisse. Ohne `run.json` ist nicht festgehalten, zu welchen Einstellungen die Dateien gehören; ein Abbruch ist darum die sichere Wahl gegenüber Überschreiben oder Fortsetzen.
- Ein dünner Rahmen schon bei der kleinsten Abweichung zeigt jede unsichere Teamzuordnung an, damit man sie sieht.

## Alternativen
- **Videoprüfsumme zur Wiedererkennung:** verworfen. Es bräuchte ein neues Dateiformat, und `tracks.json` soll gleich bleiben.
- **Überschreiben statt Abbruch:** verworfen, weil dabei Ergebnisse ohne Warnung verloren gehen.
- **`uncertainty` aus dem Erkennungsscore:** verworfen. Der Score misst die Erkennung, nicht die Zuordnung zu einer Person.
- **`uncertainty` aus der Teamunsicherheit:** verworfen. Die Teamstufe liefert die Unsicherheit je Spur; sie in `tracks.json` zu übernehmen, würde die Spurdatei von der Teamstufe abhängig machen.
- **`UNCERTAIN_ABOVE` 0,5:** verworfen zugunsten von 0,0. Bei 0,5 blieben die Spuren mit mäßiger Unsicherheit dick. Nach der Sichtprüfung zu T5b2 zeigte die dünne Linie gemischte Spuren praktisch nicht.

## Messung
Quelle: Handlauf des Backends auf `data\ergebnis\t6_clip1\` (nicht im Git), hier wiedergegeben, **nicht von der Dokumentation nachgemessen**.

- Laufzeit: Erkennung 447,7 s, Kamera 62,1 s, Tracking 0,57 s, Teams 16,0 s, Darstellung 56,8 s. Zusammen rund 9,7 min für 60 s Video.
- Ergebnis: 73 Spuren; team_a 26, team_b 21, Schiedsrichter 3, off_field 23; Wechselrate 46,0 %.
- `tracks.json` ist nach Angabe feldgleich zu run-005.
- 23 von 50 Spuren mit Klasse sind dünn.
- Zweiter Aufruf in denselben Ordner: Exit 2, nichts verändert.

## Vorbehalt
- **Ein Video, ein Lauf:** Die Laufzeit gilt für dieses Video auf dieser Hardware.
- **Abbruch mitten im Lauf:** Es bleibt ein Ordner mit Teilergebnissen zurück; ein neuer Ordner ist nötig. Das Aufräumen ist nicht automatisch.
- **Unmöglicher Ausgabepfad** (im Review gefunden, behoben): `--out` wird nach allen Prüfungen sofort angelegt, der Abbruch kommt vor der Erkennung. Bei einem späteren Fehler kann ein leerer Ordner bleiben.
- **Installationshinweis nur mit Fakes geprüft:** Der Hinweis, welcher Befehl fehlende Bibliotheken nachinstalliert, ist nicht mit einer echten leeren Umgebung geprüft.
- **Kein Test für `python -m`:** Ein erfolgreicher Lauf über `python -m matchstats run` ist nicht mehr automatisch getestet.
- **Der Dünn-Schwellwert 0,0** ist eine Festlegung, keine Messung.
