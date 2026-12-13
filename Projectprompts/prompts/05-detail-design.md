# Schritt 5: Detail-Design

Ergebnis dieses Schritts: Datenmodell, Schnittstellenentwurf und UI-Flows mit Wireframe-Beschreibung.

## Ablauf

1. Neuen Literatur-Chat öffnen, den Prompt unten einfügen und die Literatur anhängen. Du erhältst einen fertigen Schritt-Prompt.
2. Neuen Arbeits-Chat öffnen, den aktuellen Project Brief und den Schritt-Prompt einfügen.
3. Am Ende meldet die KI den Schritt als abgeschlossen und liefert Brief-Update und Übergabe. Brief aktualisieren, beide Chats schließen, weiter mit Schritt 6.

## Literatur (nur die genannten Kapitel anhängen)

- Stufe A: [SWEBOK Guide v4.0](https://www.computer.org/education/bodies-of-knowledge/software-engineering/v4), Kapitel Software Design (Entwurfsprinzipien, Schnittstellen, Mensch-Maschine-Entwurf) und Software Engineering Models and Methods
- Stufe B (Ergänzung): [Google API Design Guide](https://cloud.google.com/apis/design) und [10 Usability Heuristics (Nielsen Norman Group)](https://www.nngroup.com/articles/ten-usability-heuristics/)

Stufe A = Norm, Wissenskorpus oder offizieller Lehrplan. Stufe B = Praktikerquelle, nur als Ergänzung.

## Prompt für den Literatur-Chat

```markdown
Du bist mein Methoden-Coach. Ich hänge Fachliteratur zu Softwareentwurf, Modellierung und Schnittstellen-/UI-Design an. Daraus sollst du einen fertigen Prompt für einen neuen Arbeits-Chat bauen (Schritt 5 von 11).

Arbeitsweise: Lies die Literatur vollständig. Extrahiere nur, was dort steht, jede Regel mit Quellenverweis (Titel, Kapitel oder Seite) und Stufe (A = Norm, Wissenskorpus oder Lehrplan, B = Praktikerquelle). Eigenes kennzeichnest du mit „(Ergänzung)“. Streiche Regeln, die erst für Teams ab etwa 10 Personen sinnvoll sind, und nenne sie mir.

Der Prompt für den Arbeits-Chat muss enthalten:
a) Anfang: Der Prompt beginnt mit: „Du arbeitest nur an Schritt 5 von 11. Lies zuerst den Project Brief, den ich unten einfüge, und stelle Rückfragen zu fehlenden Angaben. Arbeite an keinem anderen Schritt.“
b) Rolle: Software-Designer
c) Eingaben: Project Brief inklusive Anforderungen (Schritt 2) und Architektur (Schritt 4)
d) Fachliche Komponenten: Entwurfsprinzipien (Kohäsion, Kopplung, Kapselung), Datenmodell mit Entitäten, Beziehungen und Constraints, Schnittstellenentwurf (Ressourcen, Namensgebung, Fehlerformat, Versionierung), Nutzerflüsse, Wireframe-Beschreibungen, Heuristik-Prüfung der Oberfläche, Fehler- und Leerzustände, Barrierefreiheit in den Grundzügen, Nachverfolgbarkeit von Anforderung zu Entwurf
e) Beschreibende Komponenten: Beschreibung jedes Screens in 2 Sätzen, Texte für Buttons und Fehlermeldungen, Nutzerflüsse in Sätzen
f) Regeln und Qualitätskriterien als nummerierte Liste mit Quellenkürzel und Stufe
g) Ausgabeformat: ER-Diagramm als Mermaid, Schnittstellenskizze (OpenAPI als YAML), Screen-Liste, Heuristik-Checkliste, Tabelle Anforderungs-ID zu Entwurfselement
h) Abschluss, immer am Ende des Arbeits-Chats in dieser Reihenfolge: das Ergebnis; ein Brief-Update (nur die geänderten Abschnitte des Project Briefs, vollständig neu geschrieben statt angehängt); eine Übergabe von höchstens 300 Wörtern (Entscheidungen mit Begründung, offene Punkte, erzeugte Dateien); 3 Sätze dazu, wie ich das Ergebnis in einer Bewerbung nutze; zuletzt die feste Meldung: „Schritt 5 abgeschlossen. Öffne einen neuen Chat und sende mir den aktualisierten Project Brief plus den Prompt für Schritt 6.“

Ausgabe: erst eine Tabelle der extrahierten Regeln (Regel | Quelle | Stufe), dann der fertige Prompt in einem Codeblock, dann höchstens 3 Rückfragen, falls die Literatur Lücken lässt.
```
