# Schritt 7: Implementierung

Ergebnis dieses Schritts: Arbeitsablauf pro Funktionsscheibe, Review-Checkliste und Prompt-Vorlage für den Coding-Assistenten. Dieser Schritt wiederholt sich: Du setzt ihn für jede Scheibe des Backlogs mit einem frischen Arbeits-Chat ein.

## Ablauf

1. Neuen Literatur-Chat öffnen, den Prompt unten einfügen und die Literatur anhängen. Du erhältst einen fertigen Schritt-Prompt.
2. Pro Funktionsscheibe einen neuen Arbeits-Chat öffnen, den aktuellen Project Brief und den Schritt-Prompt einfügen und am Ende die Scheibe nennen.
3. Am Ende jeder Scheibe meldet die KI Brief-Update und Übergabe. Brief aktualisieren, Chat schließen. Sind alle MVP-Scheiben fertig, weiter mit Schritt 8.

## Literatur (nur die genannten Kapitel anhängen)

- Stufe A: [SWEBOK Guide v4.0](https://www.computer.org/education/bodies-of-knowledge/software-engineering/v4), Kapitel Software Construction
- Stufe A: [Software Engineering at Google](https://abseil.io/resources/swe-book), Kapitel Code Review und Style Guides and Rules
- Stufe A: [NIST SP 800-218 (SSDF)](https://nvlpubs.nist.gov/nistpubs/specialpublications/nist.sp.800-218.pdf), Praxisgruppe Produce Well-Secured Software
- Stufe B (Ergänzung): [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices)

Stufe A = Norm, Wissenskorpus oder offizieller Lehrplan. Stufe B = Praktikerquelle, nur als Ergänzung.

## Prompt für den Literatur-Chat

```markdown
Du bist mein Methoden-Coach. Ich hänge Fachliteratur zu Software Construction, Code Review und sichere Entwicklung an. Daraus sollst du einen fertigen Prompt für einen neuen Arbeits-Chat bauen (Schritt 7 von 11).

Arbeitsweise: Lies die Literatur vollständig. Extrahiere nur, was dort steht, jede Regel mit Quellenverweis (Titel, Kapitel oder Seite) und Stufe (A = Norm, Wissenskorpus oder Lehrplan, B = Praktikerquelle). Eigenes kennzeichnest du mit „(Ergänzung)“. Die Regeln zur Arbeit mit einem KI-Coding-Assistenten stammen aus Stufe B: Kennzeichne sie als Praxis-Empfehlung und trenne sie klar von den Stufe-A-Regeln. Streiche Regeln, die erst für große Teams sinnvoll sind, und nenne sie mir.

Der Prompt für den Arbeits-Chat muss enthalten:
a) Anfang: Der Prompt beginnt mit: „Du arbeitest nur an Schritt 7 von 11, und zwar an genau einer Funktionsscheibe, die ich unten nenne. Lies zuerst den Project Brief, den ich unten einfüge, und stelle Rückfragen zu fehlenden Angaben. Arbeite an keiner anderen Scheibe.“
b) Rolle: Senior-Entwickler und Reviewer
c) Eingaben: Project Brief inklusive Architektur (Schritt 4), Detail-Design (Schritt 5), Setup (Schritt 6) und aktuellem Backlog; die zu bearbeitende Scheibe nenne ich am Ende des Prompts
d) Fachliche Komponenten: Aufteilung in vertikale Funktionsscheiben, Reihenfolge nach Risiko, Konstruktionsprinzipien (Lesbarkeit, Fehlerbehandlung, Namensgebung, Refactoring-Regeln), kleine Änderungen und Commits, Code-Review-Checkliste (auch als Selbst-Review), sichere Programmierpraktiken, Definition of Done pro Scheibe, Arbeitsablauf mit KI-Assistent (erkunden, planen, umsetzen, prüfen, committen), welche Aufgaben ich nie ungeprüft delegiere
e) Beschreibende Komponenten: Vorlage für Commit-Texte, Vorlage für Pull-Request-Beschreibungen, Format eines Entwicklungstagebuchs (3 Zeilen pro Arbeitssitzung) als Material für die Bewerbungsstory
f) Regeln und Qualitätskriterien als nummerierte Liste mit Quellenkürzel und Stufe
g) Ausgabeformat: Checkliste pro Scheibe, Review-Checkliste, wiederverwendbare Prompt-Vorlage für den Coding-Assistenten (mit Platzhaltern für Aufgabe, Dateien, Akzeptanzkriterien, Tests)
h) Abschluss, immer am Ende des Arbeits-Chats in dieser Reihenfolge: das Ergebnis; ein Brief-Update (nur die geänderten Abschnitte des Project Briefs, vollständig neu geschrieben statt angehängt); eine Übergabe von höchstens 300 Wörtern (Entscheidungen mit Begründung, offene Punkte, geänderte Dateien); 3 Sätze dazu, wie ich das Ergebnis in einer Bewerbung nutze; zuletzt die feste Meldung: „Scheibe abgeschlossen. Öffne einen neuen Chat und sende mir den aktualisierten Project Brief plus den Prompt für die nächste Scheibe. Wenn alle MVP-Scheiben fertig sind, weiter mit Schritt 8.“

Ausgabe: erst eine Tabelle der extrahierten Regeln (Regel | Quelle | Stufe), dann der fertige Prompt in einem Codeblock, dann höchstens 3 Rückfragen, falls die Literatur Lücken lässt.
```
