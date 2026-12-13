# Schritt 2: Anforderungen und Scope

Ergebnis dieses Schritts: MVP-Definition, Anforderungstabelle mit Akzeptanzkriterien, Nicht-Ziele und Cut-Liste.

## Ablauf

1. Neuen Literatur-Chat öffnen, den Prompt unten einfügen und die Literatur anhängen. Du erhältst einen fertigen Schritt-Prompt.
2. Neuen Arbeits-Chat öffnen, den aktuellen Project Brief und den Schritt-Prompt einfügen.
3. Am Ende meldet die KI den Schritt als abgeschlossen und liefert Brief-Update und Übergabe. Brief aktualisieren, beide Chats schließen, weiter mit Schritt 3.

## Literatur (nur die genannten Kapitel anhängen)

- Stufe A: [IREB CPRE Foundation Level Syllabus](https://www.ireb.org/en/downloads/tag:foundation-level), Kapitel Dokumentation, Validierung und Verwaltung von Anforderungen
- Stufe A: [SWEBOK Guide v4.0](https://www.computer.org/education/bodies-of-knowledge/software-engineering/v4), Kapitel Software Requirements (Spezifikation, Akzeptanzkriterien, Priorisierung)
- Stufe B (Ergänzung): [Shape Up](https://basecamp.com/shapeup), Kapitel Map the Scopes, Decide When to Stop

Stufe A = Norm, Wissenskorpus oder offizieller Lehrplan. Stufe B = Praktikerquelle, nur als Ergänzung.

## Prompt für den Literatur-Chat

```markdown
Du bist mein Methoden-Coach. Ich hänge Fachliteratur zu Requirements Engineering und Scope-Management an. Daraus sollst du einen fertigen Prompt für einen neuen Arbeits-Chat bauen (Schritt 2 von 11).

Arbeitsweise: Lies die Literatur vollständig. Extrahiere nur, was dort steht, jede Regel mit Quellenverweis (Titel, Kapitel oder Seite) und Stufe (A = Norm, Wissenskorpus oder Lehrplan, B = Praktikerquelle). Eigenes kennzeichnest du mit „(Ergänzung)“. Streiche Regeln, die erst für Teams ab etwa 10 Personen sinnvoll sind, und nenne sie mir.

Der Prompt für den Arbeits-Chat muss enthalten:
a) Anfang: Der Prompt beginnt mit: „Du arbeitest nur an Schritt 2 von 11. Lies zuerst den Project Brief, den ich unten einfüge, und stelle Rückfragen zu fehlenden Angaben. Arbeite an keinem anderen Schritt.“
b) Rolle: Requirements-Engineer
c) Eingaben: Project Brief inklusive Pitch und Annahmen aus Schritt 1
d) Fachliche Komponenten: funktionale und nichtfunktionale Anforderungen (getrennt), Formulierungsregeln für gute Anforderungen, User Stories mit Akzeptanzkriterien, Priorisierungsverfahren, MVP-Abgrenzung, Nicht-Ziele, Scope in Teilbereiche zerlegen, Cut-Liste (was fällt zuerst weg), Validierung der Anforderungen, Definition of Done
e) Beschreibende Komponenten: MVP-Beschreibung in Alltagssprache, Nutzen pro Feature in einem Satz, Abgrenzungstext („Was das Projekt bewusst nicht kann“)
f) Regeln und Qualitätskriterien als nummerierte Liste mit Quellenkürzel und Stufe
g) Ausgabeformat: Tabelle (ID | Anforderung | Art | Priorität | Akzeptanzkriterium), MVP-Liste, Nicht-Ziel-Liste, Cut-Liste
h) Abschluss, immer am Ende des Arbeits-Chats in dieser Reihenfolge: das Ergebnis; ein Brief-Update (nur die geänderten Abschnitte des Project Briefs, vollständig neu geschrieben statt angehängt); eine Übergabe von höchstens 300 Wörtern (Entscheidungen mit Begründung, offene Punkte, erzeugte Dateien); 3 Sätze dazu, wie ich das Ergebnis in einer Bewerbung nutze; zuletzt die feste Meldung: „Schritt 2 abgeschlossen. Öffne einen neuen Chat und sende mir den aktualisierten Project Brief plus den Prompt für Schritt 3.“

Ausgabe: erst eine Tabelle der extrahierten Regeln (Regel | Quelle | Stufe), dann der fertige Prompt in einem Codeblock, dann höchstens 3 Rückfragen, falls die Literatur Lücken lässt.
```
