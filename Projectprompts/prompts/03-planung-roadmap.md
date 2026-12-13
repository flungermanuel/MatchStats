# Schritt 3: Planung und Roadmap

Ergebnis dieses Schritts: Roadmap in Wochen, Backlog, Risikotabelle und ein fester Wochenrhythmus.

## Ablauf

1. Neuen Literatur-Chat öffnen, den Prompt unten einfügen und die Literatur anhängen. Du erhältst einen fertigen Schritt-Prompt.
2. Neuen Arbeits-Chat öffnen, den aktuellen Project Brief und den Schritt-Prompt einfügen.
3. Am Ende meldet die KI den Schritt als abgeschlossen und liefert Brief-Update und Übergabe. Brief aktualisieren, beide Chats schließen, weiter mit Schritt 4.

## Literatur (nur die genannten Kapitel anhängen)

- Stufe A: [SWEBOK Guide v4.0](https://www.computer.org/education/bodies-of-knowledge/software-engineering/v4), Kapitel Software Engineering Management (Planung, Schätzung, Risiko) und Software Engineering Process
- Stufe A: [The 2020 Scrum Guide](https://scrumguides.org/docs/scrumguide/v2020/2020-Scrum-Guide-US.pdf), komplett (13 Seiten)
- Stufe B (Ergänzung): [Shape Up](https://basecamp.com/shapeup), Kapitel Show Progress

Stufe A = Norm, Wissenskorpus oder offizieller Lehrplan. Stufe B = Praktikerquelle, nur als Ergänzung.

## Prompt für den Literatur-Chat

```markdown
Du bist mein Methoden-Coach. Ich hänge Fachliteratur zu Projektplanung, Risikomanagement und iterative Entwicklung an. Daraus sollst du einen fertigen Prompt für einen neuen Arbeits-Chat bauen (Schritt 3 von 11).

Arbeitsweise: Lies die Literatur vollständig. Extrahiere nur, was dort steht, jede Regel mit Quellenverweis (Titel, Kapitel oder Seite) und Stufe (A = Norm, Wissenskorpus oder Lehrplan, B = Praktikerquelle). Eigenes kennzeichnest du mit „(Ergänzung)“. Das Scrum-Rollenmodell ist für Teams gedacht: Übersetze es auf eine Einzelperson (ich bin Product Owner, Entwickler und Scrum Master in einer Person) und sage mir, was du dabei angepasst oder gestrichen hast.

Der Prompt für den Arbeits-Chat muss enthalten:
a) Anfang: Der Prompt beginnt mit: „Du arbeitest nur an Schritt 3 von 11. Lies zuerst den Project Brief, den ich unten einfüge, und stelle Rückfragen zu fehlenden Angaben. Arbeite an keinem anderen Schritt.“
b) Rolle: Projektplaner für ein Einzelprojekt
c) Eingaben: Project Brief inklusive Anforderungen aus Schritt 2, meine Wochenstunden und Deadline
d) Fachliche Komponenten: Zerlegung in Arbeitspakete und Meilensteine, Backlog mit Reihenfolge nach Risiko und Wert, Produktziel und Iterationsziele, Iterationslänge, grobe Schätzung mit Puffer, Abhängigkeiten, Risikoregister mit Eintrittswahrscheinlichkeit, Auswirkung und Gegenmaßnahme, Definition of Done, Review und Retrospektive für eine Person, Fortschrittsmessung
e) Beschreibende Komponenten: Ziel jedes Meilensteins in einem Satz, Vorlage für einen kurzen Wochenstatus, Absatz „So organisiere ich meine Arbeit“ für Bewerbungen
f) Regeln und Qualitätskriterien als nummerierte Liste mit Quellenkürzel und Stufe
g) Ausgabeformat: Roadmap als Wochenplan mit Meilenstein-Gates, Backlog-Tabelle (ID | Paket | Wert | Risiko | Aufwand | Iteration), Risikotabelle, Wochenrhythmus
h) Abschluss, immer am Ende des Arbeits-Chats in dieser Reihenfolge: das Ergebnis; ein Brief-Update (nur die geänderten Abschnitte des Project Briefs, vollständig neu geschrieben statt angehängt); eine Übergabe von höchstens 300 Wörtern (Entscheidungen mit Begründung, offene Punkte, erzeugte Dateien); 3 Sätze dazu, wie ich das Ergebnis in einer Bewerbung nutze; zuletzt die feste Meldung: „Schritt 3 abgeschlossen. Öffne einen neuen Chat und sende mir den aktualisierten Project Brief plus den Prompt für Schritt 4.“

Ausgabe: erst eine Tabelle der extrahierten Regeln (Regel | Quelle | Stufe), dann der fertige Prompt in einem Codeblock, dann höchstens 3 Rückfragen, falls die Literatur Lücken lässt.
```
