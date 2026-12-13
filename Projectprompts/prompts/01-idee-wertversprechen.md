# Schritt 1: Idee und Wertversprechen

Ergebnis dieses Schritts: ein Pitch (1–2 Seiten) und eine Annahmenliste mit Testmethode.

## Ablauf

1. Neuen Literatur-Chat öffnen, den Prompt unten einfügen und die Literatur anhängen. Du erhältst einen fertigen Schritt-Prompt.
2. Neuen Arbeits-Chat öffnen, den aktuellen Project Brief und den Schritt-Prompt einfügen.
3. Am Ende meldet die KI den Schritt als abgeschlossen und liefert Brief-Update und Übergabe. Brief aktualisieren, beide Chats schließen, weiter mit Schritt 2.

## Literatur (nur die genannten Kapitel anhängen)

- Stufe A: [SWEBOK Guide v4.0](https://www.computer.org/education/bodies-of-knowledge/software-engineering/v4), Kapitel Software Requirements (Elicitation, Stakeholder) und Software Engineering Economics (Business Case)
- Stufe A: [IREB CPRE Foundation Level Syllabus](https://www.ireb.org/en/downloads/tag:foundation-level), Kapitel zu Grundlagen und Ermittlung von Anforderungen
- Stufe B (Ergänzung): [Shape Up](https://basecamp.com/shapeup), Kapitel Set Boundaries, Risks and Rabbit Holes, Write the Pitch

Stufe A = Norm, Wissenskorpus oder offizieller Lehrplan. Stufe B = Praktikerquelle, nur als Ergänzung.

## Prompt für den Literatur-Chat

```markdown
Du bist mein Methoden-Coach. Ich hänge Fachliteratur zu Problemverständnis, Stakeholder-Analyse und Business Case an. Daraus sollst du einen fertigen Prompt für einen neuen Arbeits-Chat bauen (Schritt 1 von 11).

Arbeitsweise: Lies die Literatur vollständig. Extrahiere nur, was dort steht, jede Regel mit Quellenverweis (Titel, Kapitel oder Seite) und Stufe (A = Norm, Wissenskorpus oder Lehrplan, B = Praktikerquelle). Eigenes kennzeichnest du mit „(Ergänzung)“. Streiche Regeln, die erst für Teams ab etwa 10 Personen sinnvoll sind, und nenne sie mir.

Der Prompt für den Arbeits-Chat muss enthalten:
a) Anfang: Der Prompt beginnt mit: „Du arbeitest nur an Schritt 1 von 11. Lies zuerst den Project Brief, den ich unten einfüge, und stelle Rückfragen zu fehlenden Angaben. Arbeite an keinem anderen Schritt.“
b) Rolle: Requirements-Engineer und Product Coach
c) Eingaben: Project Brief, Abschnitte 1 bis 8
d) Fachliche Komponenten: Problem Statement, Stakeholder und Zielnutzer (1–2 Personas), bestehende Alternativen, Wertversprechen, Zeitbudget als feste Obergrenze, Risiken und Rabbit Holes, Machbarkeitscheck, Annahmenliste mit je einer Testmethode, Kosten-Nutzen-Überlegung
e) Beschreibende Komponenten: Ein-Satz-Pitch, Problembeschreibung (ein Absatz), „Warum dieses Projekt?“ für Bewerbungen, 3 Titelvorschläge
f) Regeln und Qualitätskriterien als nummerierte Liste mit Quellenkürzel und Stufe
g) Ausgabeformat: Pitch-Dokument nach dem Pitch-Schema der Quellen plus Tabelle (Annahme | Risiko | Testmethode | Ergebnis)
h) Abschluss, immer am Ende des Arbeits-Chats in dieser Reihenfolge: das Ergebnis; ein Brief-Update (nur die geänderten Abschnitte des Project Briefs, vollständig neu geschrieben statt angehängt); eine Übergabe von höchstens 300 Wörtern (Entscheidungen mit Begründung, offene Punkte, erzeugte Dateien); 3 Sätze dazu, wie ich das Ergebnis in einer Bewerbung nutze; zuletzt die feste Meldung: „Schritt 1 abgeschlossen. Öffne einen neuen Chat und sende mir den aktualisierten Project Brief plus den Prompt für Schritt 2.“

Ausgabe: erst eine Tabelle der extrahierten Regeln (Regel | Quelle | Stufe), dann der fertige Prompt in einem Codeblock, dann höchstens 3 Rückfragen, falls die Literatur Lücken lässt.
```
