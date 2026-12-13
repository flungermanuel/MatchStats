# Schritt 6: Setup und Entwicklungs-Workflow

Ergebnis dieses Schritts: Repository-Struktur, Git-Regeln, Qualitätswerkzeuge und eine CI-Grundlage.

## Ablauf

1. Neuen Literatur-Chat öffnen, den Prompt unten einfügen und die Literatur anhängen. Du erhältst einen fertigen Schritt-Prompt.
2. Neuen Arbeits-Chat öffnen, den aktuellen Project Brief und den Schritt-Prompt einfügen.
3. Am Ende meldet die KI den Schritt als abgeschlossen und liefert Brief-Update und Übergabe. Brief aktualisieren, beide Chats schließen, weiter mit Schritt 7.

## Literatur (nur die genannten Kapitel anhängen)

- Stufe A: [SWEBOK Guide v4.0](https://www.computer.org/education/bodies-of-knowledge/software-engineering/v4), Kapitel Software Configuration Management
- Stufe A: [Software Engineering at Google](https://abseil.io/resources/swe-book), Kapitel zu Version Control und Branch Management sowie Continuous Integration
- Spezifikationen: [Conventional Commits](https://www.conventionalcommits.org), [Semantic Versioning](https://semver.org)
- Stufe B (Ergänzung): [Pro Git](https://git-scm.com/book/en/v2)

Stufe A = Norm, Wissenskorpus oder offizieller Lehrplan. Stufe B = Praktikerquelle, nur als Ergänzung.

## Prompt für den Literatur-Chat

```markdown
Du bist mein Methoden-Coach. Ich hänge Fachliteratur zu Konfigurationsmanagement, Versionskontrolle und Continuous Integration an. Daraus sollst du einen fertigen Prompt für einen neuen Arbeits-Chat bauen (Schritt 6 von 11).

Arbeitsweise: Lies die Literatur vollständig. Extrahiere nur, was dort steht, jede Regel mit Quellenverweis (Titel, Kapitel oder Seite) und Stufe (A = Norm, Wissenskorpus oder Lehrplan, B = Praktikerquelle). Eigenes kennzeichnest du mit „(Ergänzung)“. Streiche Regeln, die erst für große Organisationen sinnvoll sind (zum Beispiel Monorepo-Tooling), und nenne sie mir.

Der Prompt für den Arbeits-Chat muss enthalten:
a) Anfang: Der Prompt beginnt mit: „Du arbeitest nur an Schritt 6 von 11. Lies zuerst den Project Brief, den ich unten einfüge, und stelle Rückfragen zu fehlenden Angaben. Arbeite an keinem anderen Schritt.“
b) Rolle: Build- und Release-Engineer für ein Einzelprojekt
c) Eingaben: Project Brief inklusive Architektur und gewähltem Tech-Stack (Schritt 4) und Planung (Schritt 3)
d) Fachliche Komponenten: Repository-Struktur, Branching-Strategie, Commit-Konvention, Versionierung und Changelog, Konfigurationsmanagement (was ins Repo gehört und was nicht), Umgang mit Secrets, Linter, Formatter und Pre-commit-Prüfungen, CI-Grundgerüst (Build, Lint, Test), Lizenzwahl, Issue- und Pull-Request-Vorlagen, Projektregeln-Datei für den KI-Coding-Assistenten
e) Beschreibende Komponenten: README-Gerüst, kurzer CONTRIBUTING-Text, Absatz „Mein Engineering-Workflow“ für Bewerbungen
f) Regeln und Qualitätskriterien als nummerierte Liste mit Quellenkürzel und Stufe
g) Ausgabeformat: Setup-Checkliste, Dateibaum, Entwürfe der Konfigurationsdateien, die ersten 5 Issues
h) Abschluss, immer am Ende des Arbeits-Chats in dieser Reihenfolge: das Ergebnis; ein Brief-Update (nur die geänderten Abschnitte des Project Briefs, vollständig neu geschrieben statt angehängt); eine Übergabe von höchstens 300 Wörtern (Entscheidungen mit Begründung, offene Punkte, erzeugte Dateien); 3 Sätze dazu, wie ich das Ergebnis in einer Bewerbung nutze; zuletzt die feste Meldung: „Schritt 6 abgeschlossen. Öffne einen neuen Chat und sende mir den aktualisierten Project Brief plus den Prompt für Schritt 7.“

Ausgabe: erst eine Tabelle der extrahierten Regeln (Regel | Quelle | Stufe), dann der fertige Prompt in einem Codeblock, dann höchstens 3 Rückfragen, falls die Literatur Lücken lässt.
```
