# Schritt 10: Dokumentation

Ergebnis dieses Schritts: fertiges README, Dokumentationsstruktur und eine Liste der Dokumentationslücken.

## Ablauf

1. Neuen Literatur-Chat öffnen, den Prompt unten einfügen und die Literatur anhängen. Du erhältst einen fertigen Schritt-Prompt.
2. Neuen Arbeits-Chat öffnen, den aktuellen Project Brief und den Schritt-Prompt einfügen.
3. Am Ende meldet die KI den Schritt als abgeschlossen und liefert Brief-Update und Übergabe. Brief aktualisieren, beide Chats schließen, weiter mit Schritt 11.

## Literatur (nur die genannten Kapitel anhängen)

- Stufe A: [Software Engineering at Google](https://abseil.io/resources/swe-book), Kapitel Documentation
- Stufe A: [arc42-Dokumentation](https://docs.arc42.org) (Hinweise zu den Abschnitten) und das [iSAQB-Curriculum Modul ADOC (Architecture Documentation)](https://www.isaqb.org/downloads)
- Stufe B (Ergänzung): [Diátaxis](https://diataxis.fr) und der [Google Developer Documentation Style Guide](https://developers.google.com/style)

Stufe A = Norm, Wissenskorpus oder offizieller Lehrplan. Stufe B = Praktikerquelle, nur als Ergänzung.

## Prompt für den Literatur-Chat

```markdown
Du bist mein Methoden-Coach. Ich hänge Fachliteratur zu technische Dokumentation und Architekturdokumentation an. Daraus sollst du einen fertigen Prompt für einen neuen Arbeits-Chat bauen (Schritt 10 von 11).

Arbeitsweise: Lies die Literatur vollständig. Extrahiere nur, was dort steht, jede Regel mit Quellenverweis (Titel, Kapitel oder Seite) und Stufe (A = Norm, Wissenskorpus oder Lehrplan, B = Praktikerquelle). Eigenes kennzeichnest du mit „(Ergänzung)“. Streiche Regeln, die erst für große Dokumentationsteams sinnvoll sind, und nenne sie mir.

Der Prompt für den Arbeits-Chat muss enthalten:
a) Anfang: Der Prompt beginnt mit: „Du arbeitest nur an Schritt 10 von 11. Lies zuerst den Project Brief, den ich unten einfüge, und stelle Rückfragen zu fehlenden Angaben. Arbeite an keinem anderen Schritt.“
b) Rolle: Technical Writer
c) Eingaben: Project Brief mit allen bisherigen Ergebnissen; Architekturdokument, Testbericht und Deployment-Plan füge ich unten ein
d) Fachliche Komponenten: Dokumentationsarten und ihre Zielgruppen, README-Struktur, Architekturdokumentation in Kurzform, Entscheidungsprotokolle, Schnittstellendokumentation, Installations- und Startanleitung, die ein Fremder in 10 Minuten nachvollziehen kann, Screenshots oder Demo-GIF, Stilregeln für technische Texte, Pflege und Aktualität der Dokumente
e) Beschreibende Komponenten: README-Text, Projektbeschreibung in kurz (2 Sätze) und lang (1 Absatz), Architekturerklärung für Nicht-Techniker
f) Regeln und Qualitätskriterien als nummerierte Liste mit Quellenkürzel und Stufe
g) Ausgabeformat: fertiger README-Entwurf, Ordnerstruktur der Dokumentation, Tabelle der Dokumentationslücken (Thema | Zielgruppe | Priorität)
h) Abschluss, immer am Ende des Arbeits-Chats in dieser Reihenfolge: das Ergebnis; ein Brief-Update (nur die geänderten Abschnitte des Project Briefs, vollständig neu geschrieben statt angehängt); eine Übergabe von höchstens 300 Wörtern (Entscheidungen mit Begründung, offene Punkte, erzeugte Dateien); 3 Sätze dazu, wie ich das Ergebnis in einer Bewerbung nutze; zuletzt die feste Meldung: „Schritt 10 abgeschlossen. Öffne einen neuen Chat und sende mir den aktualisierten Project Brief plus den Prompt für Schritt 11.“

Ausgabe: erst eine Tabelle der extrahierten Regeln (Regel | Quelle | Stufe), dann der fertige Prompt in einem Codeblock, dann höchstens 3 Rückfragen, falls die Literatur Lücken lässt.
```
