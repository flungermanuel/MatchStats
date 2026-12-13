# matchstats: Idee und Nutzen (Schritt 01, 13.12.2026)

## Pitch
matchstats macht aus einem selbst gefilmten Amateurspiel automatisch einen PDF-Bericht mit Heatmaps und einfachen Kennzahlen, damit Trainer und Analysten einen groben Überblick bekommen, ohne das Spiel nochmal anzuschauen.

Die Werte sind **Anhaltswerte**, keine exakten Messungen. Entschieden in Schritt 02 (13.12.2026): keine automatische Kalibrierung und kein PDF im Projekt; Team-Kennzahlen nur als freiwillige Zusatzaufgabe. Siehe `docs/anforderungen.md`.

## Beispiel
- **Heute:** Ein Trainer hat 90 Minuten Video. Wer wissen will, wo das Team stand, schaut, spult und merkt es sich. Am Ende bleibt ein Eindruck, gezählt ist nichts.
- **Mit matchstats:** Video rein, Bericht raus: Video mit markierten Spielern und Teams, Draufsicht, Heatmap pro Team, einfache Kennzahlen (z. B. Breite, Tiefe, Schwerpunkt). Abschnitte ohne verlässliche Kalibrierung (z. B. Zoom auf Torjubel) gelten als „unbekannt“ und werden nicht mitgezählt.

## Für wen
1. **Videoanalyst oder Co-Trainer im Amateurverein** (Hauptperson): schneidet heute Szenen von Hand und nutzt den Bericht als Startpunkt.
2. **Trainer eines Amateurvereins:** will nach dem Spiel in wenigen Minuten sehen, wo das Team gespielt hat.

Mit keiner dieser Personen wurde bisher gesprochen.

## Bestehende Alternativen (aus Vorwissen, nicht aktuell geprüft)
Veo, Pixellot (KI-Kamera mit Abo), Hudl, Wyscout (Profi-Plattformen), GPS-Westen (Hardware pro Spieler): alle kostenpflichtig. Open-Source-Bausteine wie `roboflow/sports` sind Bausätze, kein fertiges Werkzeug. **Nische von matchstats:** kostenlos, eigenes Video von beliebiger Kamera, läuft auf der CPU. Ungeprüft: Preise, Funktionsumfang, ob es ein kostenloses Werkzeug mit gleichem Ziel gibt.

## Warum für Bewerbungen
Wichtigste Punkte: **sichtbares Ergebnis** (Video, Heatmap, PDF) und **AI-led Entwicklung** (Aufgaben formulieren, Pläne der KI prüfen, Code erklären). Dazu: echte Pipeline mit Zwischenergebnissen, Schichtenarchitektur mit Architekturtest, ehrliches Messen mit offenen Schwächen.

## Annahmen
| # | Annahme | Risiko | Wie prüfen | Ergebnis |
|---|---|---|---|---|
| 1 | Ein fertiges Spielfeld-Keypoint-Modell (z. B. aus `roboflow/sports`) findet auf eigenen Aufnahmen (6-m-Stativ, Full HD) oft genug mindestens 4 Feldpunkte | hoch | Spike: 10 Standbilder aus clip1, zählen, wo ≥ 4 Punkte richtig liegen | offen |
| 2 | Eine grob geschätzte Kalibrierung reicht für brauchbare Anhaltswerte | mittel | Minimap ansehen; Plausibilität (Spieler im Feld, Feldmaße stimmen grob) | offen |
| 3 | Lizenz des Keypoint-Modells passt (vermutlich AGPL-3.0 über Ultralytics) | mittel | Lizenz von Repo und Gewichten lesen | offen |
| 4 | Laufzeit auf der CPU ist für einen Clip akzeptabel | mittel | im Spike messen | offen |
| 5 | Analysten oder Trainer würden einen groben PDF-Bericht nutzen | hoch | 1 bis 2 kurze Gespräche (Kontakt muss erst gefunden werden) | offen |
| 6 | Keine kostenlose Alternative macht genau das | niedrig (Portfolio, kein Produkt) | kurze Websuche | offen |
| 7 | Die Teamzuordnung ist gut genug für eine Team-Heatmap | mittel | Zahlen aus dem T7-Bericht | offen |
| 8 | Die Aufnahmen dürfen im Portfolio gezeigt werden (Rechte, Einwilligung) | hoch | schriftliche Absprache; Demo nur mit Punkten von oben | offen |
| 9 | 5 h pro Woche reichen für ein MVP bis Februar, auch mit automatischer Kalibrierung | hoch | nach dem Spike neu schätzen; Ende Januar ehrlich prüfen | offen |
