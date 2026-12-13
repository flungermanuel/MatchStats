# Schritt 4: Systemarchitektur und Tech-Stack

Ergebnis dieses Schritts: Architekturdokument in Kurzform mit Diagrammen und einer Liste begründeter Entscheidungen.

## Ablauf

1. Neuen Literatur-Chat öffnen, den Prompt unten einfügen und die Literatur anhängen. Du erhältst einen fertigen Schritt-Prompt.
2. Neuen Arbeits-Chat öffnen, den aktuellen Project Brief und den Schritt-Prompt einfügen.
3. Am Ende meldet die KI den Schritt als abgeschlossen und liefert Brief-Update und Übergabe. Brief aktualisieren, beide Chats schließen, weiter mit Schritt 5.

## Literatur (nur die genannten Kapitel anhängen)

- Stufe A: [SWEBOK Guide v4.0](https://www.computer.org/education/bodies-of-knowledge/software-engineering/v4), Kapitel Software Architecture (in v4 neu)
- Stufe A: [iSAQB CPSA Foundation Level Curriculum](https://public.isaqb.org/curriculum-foundation/) (PDF, EN), komplett
- Stufe A: [arc42 Template](https://arc42.org/download) mit der [arc42-Dokumentation](https://docs.arc42.org), Kapitel 1 bis 5, 9 und 11
- Stufe B (Ergänzung): [C4 model](https://c4model.com) und [The Twelve-Factor App](https://12factor.net)

Stufe A = Norm, Wissenskorpus oder offizieller Lehrplan. Stufe B = Praktikerquelle, nur als Ergänzung.

## Prompt für den Literatur-Chat

```markdown
Du bist mein Methoden-Coach. Ich hänge Fachliteratur zu Softwarearchitektur an. Daraus sollst du einen fertigen Prompt für einen neuen Arbeits-Chat bauen (Schritt 4 von 11).

Arbeitsweise: Lies die Literatur vollständig. Extrahiere nur, was dort steht, jede Regel mit Quellenverweis (Titel, Kapitel oder Seite) und Stufe (A = Norm, Wissenskorpus oder Lehrplan, B = Praktikerquelle). Eigenes kennzeichnest du mit „(Ergänzung)“. Streiche Regeln, die erst für große Organisationen sinnvoll sind, und nenne sie mir.

Der Prompt für den Arbeits-Chat muss enthalten:
a) Anfang: Der Prompt beginnt mit: „Du arbeitest nur an Schritt 4 von 11. Lies zuerst den Project Brief, den ich unten einfüge, und stelle Rückfragen zu fehlenden Angaben. Arbeite an keinem anderen Schritt.“
b) Rolle: Softwarearchitekt, der Entscheidungen begründet und Alternativen nennt
c) Eingaben: Project Brief inklusive Anforderungen (Schritt 2) und Planung (Schritt 3), meine Vorkenntnisse und Tech-Wünsche
d) Fachliche Komponenten: Qualitätsziele (die 3 bis 5 wichtigsten, priorisiert), Randbedingungen, Kontextabgrenzung, Bausteinsicht, Laufzeitsicht für 2 Kernszenarien, Verteilungssicht, Querschnittskonzepte (Fehlerbehandlung, Logging, Authentifizierung, Konfiguration), Technologieentscheidungen als Entscheidungsliste mit Alternativen und Begründung, Risiken und technische Schulden, Bewertung der Architektur gegen die Qualitätsziele
e) Beschreibende Komponenten: Architekturüberblick in einem Absatz für Nicht-Techniker, Begründung des Tech-Stacks für Recruiter, „Entscheidungen, hinter denen ich stehe“
f) Regeln und Qualitätskriterien als nummerierte Liste mit Quellenkürzel und Stufe
g) Ausgabeformat: Architekturdokument in Kurzform nach der Gliederung der Quellen, Diagramme als Mermaid-Code (Kontext, Bausteine, 2 Abläufe), Entscheidungstabelle (Entscheidung | Alternativen | Gründe | Konsequenzen)
h) Abschluss, immer am Ende des Arbeits-Chats in dieser Reihenfolge: das Ergebnis; ein Brief-Update (nur die geänderten Abschnitte des Project Briefs, vollständig neu geschrieben statt angehängt); eine Übergabe von höchstens 300 Wörtern (Entscheidungen mit Begründung, offene Punkte, erzeugte Dateien); 3 Sätze dazu, wie ich das Ergebnis in einer Bewerbung nutze; zuletzt die feste Meldung: „Schritt 4 abgeschlossen. Öffne einen neuen Chat und sende mir den aktualisierten Project Brief plus den Prompt für Schritt 5.“

Ausgabe: erst eine Tabelle der extrahierten Regeln (Regel | Quelle | Stufe), dann der fertige Prompt in einem Codeblock, dann höchstens 3 Rückfragen, falls die Literatur Lücken lässt.
```
