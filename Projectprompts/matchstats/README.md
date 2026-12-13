# Projekt-Leitfaden für matchstats

Wir gehen das **bestehende** Projekt in 12 Schritten von vorne durch. Ziel: Du weißt, worum es geht, kannst es erklären, und am Ende ist es vorzeigbar. Schon Gebautes bleibt, Lücken werden geschlossen.

## So benutzt du es
1. Neue Sitzung (oder `/clear`) in Claude Code, Projektordner.
2. Schreibe: `Lies Projectprompts/matchstats/00-start.md und führe es aus.` (dann 01, 02, ...)
3. Am Ende des Schritts: Verständnisfragen beantworten, Ergebnis ansehen, dann Commit erlauben.

Das Gedächtnis zwischen den Sitzungen ist `Projectprompts/Project-Brief.md`. Gemeinsame Regeln stehen in `regeln.md`.

## Die Schritte
| # | Schritt | Was schon da ist | Was entsteht |
|---|---|---|---|
| 00 | Start | Code bis T6, Dokumente | Project Brief |
| 01 | Idee und Nutzen | alter Projektbrief | Pitch, Annahmen |
| 02 | Anforderungen und Scope | Projektumfang, Spezifikation | Anforderungstabelle |
| 03 | Planung | Backlog | Fahrplan bis "fertig" |
| 04 | Architektur | Systemkarte, Entscheidungsnotizen | du erklärst den Aufbau |
| 05 | Detail-Design | Dateiformate, Befehle | du erklärst die Daten |
| 06 | Setup und Workflow | venv, Hook, Agenten | Arbeitsweise aufgeräumt |
| 07 | Implementierung (mehrmals) | | T7 Bericht, dann Draufsicht und Heatmap |
| 08 | Testen und Datenschutz | viele Tests | Teststrategie in einfach, Checkliste |
| 09 | Docker und CI | | Start mit einem Befehl, grüne Prüfung |
| 10 | Dokumentation | README, Zielbild | fertiges README |
| 11 | Bewerbung | | Case Study, Lebenslauf, Interviewfragen |

## Gegenüber deinen Originalen geändert
- **Ein Prompt pro Schritt** statt Literatur-Chat plus Arbeits-Chat: Claude Code liest die Projektdateien selbst.
- **Literatur ist freiwillig.** Die Regeln in diesen Prompts sind eigene Vorschläge, nicht aus der Literatur belegt. Hängst du ein Kapitel an, sollen Regeln daraus mit Quelle ergänzt werden. Die Quellenliste steht in den Originalen unter `Projectprompts/prompts/`.
- **Kein Web-Projekt:** keine Oberfläche, kein Hosting, keine Web-Security-Listen. Stattdessen Befehle, Dateiformate, Datenschutz, Docker.
