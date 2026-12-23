# Project Brief: matchstats

Stand: 19.12.2026 (Schritt 03). Verbindlich für den Umfang bleibt `docs/projektumfang.md`.

## 1. Name und Pitch
**matchstats** macht aus einem selbst gefilmten Amateurspiel ein annotiertes Video, eine Draufsicht und eine Heatmap, damit Trainer und Analysten einen groben Überblick bekommen, ohne das Spiel nochmal anzuschauen. Werte sind Anhaltswerte. Details: `docs/pitch.md`. Seit Schritt 02: Kalibrierung bleibt manuell, kein PDF; Team-Kennzahlen (Breite, Tiefe, Schwerpunkt) nur als freiwillige Zusatzaufgabe.

## 2. Bewerbungsziel
- Berufseinstieg nach dem Studienabschluss im **Sommer 2027**.
- Optional: Werkstudentenstelle im 6. Semester, dafür ein MVP (kleinste vorzeigbare Fassung) bis **Februar 2027**. Ob sich das ausgeht, ist offen.
- Zielrolle: **noch offen**.

## 3. Problem und Zielnutzer
Amateurvereine haben Videos, aber keine einfache Auswertung. Hauptperson: **Videoanalyst oder Co-Trainer im Amateurverein**, daneben der Trainer. Das ist eine Annahme. Bisher gibt es keinen Kontakt, um sie zu prüfen. Bestehende Lösungen (Veo, Pixellot, Hudl, Wyscout, GPS-Westen) kosten Geld; die Nische ist „kostenlos, eigene Kamera, CPU“ (nicht aktuell geprüft).

## 4. Wertversprechen
- Für Analyst und Trainer: grober Überblick ohne nochmal schauen, ohne teure Technik.
- Für Bewerbungen, am wichtigsten: **sichtbares Ergebnis** (Video, Heatmap, PDF) und **AI-led Entwicklung**. Dazu saubere Architektur und ehrliches Messen.

## 5. Lernziele
Hauptziel: **AI-led Programmieren** lernen und selbst so arbeiten können:
1. Aufgaben und Abnahmekriterien klar formulieren.
2. Pläne der KI prüfen und auch ablehnen.
3. Generierten Code und Tests lesen und erklären.
4. Ergebnisse prüfen (selbst ausprobieren, messen), nicht nur glauben.
5. Agenten sinnvoll und sparsam einsetzen.

## 6. Rahmen
- **5 Stunden pro Woche**, allein, in kürzeren Blöcken (2 bis 3 à 1,5 bis 2 h). Prüfungen in der ersten Februarwoche.
- Vorwissen: Grundverständnis von Python, Git und Docker; nach eigener Einschätzung kein starker Programmierer.
- Laptop ohne NVIDIA-GPU, alles auf der CPU, kein Budget für Server.
- Technik steht: Python, RF-DETR, eigener Tracker, OpenCV.

## 7. Erfolgskriterien
- **MVP (Februar, optional):** Bericht mit Zahlen, Draufsicht und Heatmap für einen Clip, README mit Demo.
- **Fertig (bis Sommer 2027):** zusätzlich CI grün, Start mit Docker, README mit Grenzen.
- Ich kann den Weg eines Videos durch den Code ohne Hilfe erklären.
- Ein Fremder kann das Projekt nach der README starten.

## 8. Nicht-Ziele
Web-Oberfläche, Hosting, Kubernetes, Ball-Erkennung, Fine-Tuning, Re-Identification, Verkauf, automatische Kalibrierung (höchstens Spike nach der Heatmap), PDF-Bericht. API mit Hintergrund-Worker: später entscheiden.

## Anforderungen (Schritt 02)
Tabelle mit Beleg je Zeile: `docs/anforderungen.md`. Erfüllt: T0, T2 bis T6, Austauschbarkeit (Architekturtest), ehrliches Messen. Teilweise: frischer Klon (T1), langsamer Vergleichstest T3b, Gesamtlaufzeit, Datenschutz (Rechte), Reproduzierbarkeit (Docker fehlt). Offen: T7-Bericht, manuelle Kalibrierung, Draufsicht/Heatmap, Docker, CI, README. Cut-Reihenfolge: Team-Kennzahlen, API, zweites Spiel, Minimap-Video, Demo-GIF, Docker.

## 9. Top-Risiken
| Risiko | Gegenmaßnahme |
|---|---|
| Zeit reicht bis Februar nicht (Prüfungen, Ferien) | MVP klein halten, Docker erst danach; Ende Januar ehrlich prüfen |
| Draufsicht bei schwenkender, zoomender Kamera ungenau oder aufwendiger als gedacht | früh mit kurzem Abschnitt testen; notfalls nur Abschnitt mit ruhiger Kamera |
| KI baut schneller, als ich verstehe | pro Aufgabe Leseliste und Fragen; keine nächste Aufgabe ohne Verständnis |
| Demo zeigt erkennbare Personen | nur Punkte von oben zeigen oder Einwilligung holen |
| Automatische Kalibrierung funktioniert auf eigenen Aufnahmen nicht | kurzer Spike (10 Standbilder, fertiges Keypoint-Modell) vor jedem Umbau; sonst Rückfall auf manuelle Kalibrierung |

## 10. Offene Fragen
- Annahmen mit Prüfweg: `docs/pitch.md`.
- Zielrolle (Softwareentwicklung, Daten/KI, DevOps)?
- Fahrplan mit Meilensteinen und Prüfpunkt 31.01.2027: `docs/backlog.md` (Schritt 03).
- Nutzungsrechte an den Aufnahmen schriftlich?

## Ist-Stand (13.12.2026)
Gebaut: Testset, Erkennung, Tracking mit Kamerabewegung, Teamzuordnung, annotiertes Video. Letzter Lauf auf clip1: 73 Spuren in 60 s (davon 23 als nicht auf dem Rasen eingestuft). Offen: Bericht, Draufsicht/Heatmap, Docker/CI, README.

## Schritt-Status
| Schritt | Thema | Status |
|---|---|---|
| 00 | Start | erledigt (13.12.2026), Ergebnis: dieser Brief |
| 01 | Idee und Nutzen | erledigt (13.12.2026), Ergebnis `docs/pitch.md`; Check: Frage 2 („unbekannt“ statt raten) gemeinsam geklärt |
| 02 | Anforderungen und Scope | Ergebnis `docs/anforderungen.md`; Entscheidung W1–W3 am 13.12.2026; erledigt. Check: Unterschied „teilweise/erfüllt“ (T1) und Durchschnitt verdeckt Torwart (F8) gemeinsam geklärt |
| 03 | Planung | Ergebnis `docs/backlog.md` (Meilensteine M0 bis M4, MVP-Ziel 21.02.2027, Fertig 14.03.2027, Schätzungen); erledigt (19.12.2026). Check: Puffer vor Kürzen (Prüfpunkt) und Grund für ruhigen Kameraabschnitt (Kalibrierung gilt nur für eine Kameraeinstellung) gemeinsam ergänzt |
| 04 | Architektur | in Arbeit (24.12.2026): `docs/architektur.md` abgeglichen, Kurzfassung und Tech-Stack ergänzt; Schichten, Befehl und Ablauf besprochen. Offen: Datentypen (Frage), Austauschbarkeit, eigene Erklärung |
| 05 | Daten und Schnittstellen | offen |
| 06 | Setup und Arbeitsweise | offen |
| 07 | Implementierung | offen |
| 08 | Testen, Datenschutz, Lizenzen | offen |
| 09 | Docker und CI | offen |
| 10 | Dokumentation | offen |
| 11 | Bewerbung | offen |
