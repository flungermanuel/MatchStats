# Schritt 11: Bewerbung und Portfolio

Ergebnis dieses Schritts: Case Study, Lebenslauf-Stichpunkte, Pitch-Texte und Interview-Vorbereitung auf Basis deines Projekts.

## Ablauf

1. Neuen Literatur-Chat öffnen, den Prompt unten einfügen und die Quellen anhängen. Du erhältst einen fertigen Schritt-Prompt.
2. Neuen Arbeits-Chat öffnen, den aktuellen Project Brief, den Schritt-Prompt und die Stellenanzeige einfügen, auf die du dich bewirbst.
3. Am Ende liefert die KI eine Liste der Beweise, die du vor der Bewerbung im Repo ergänzen solltest. Für jede weitere Bewerbung wiederholst du den Arbeits-Chat mit einer neuen Stellenanzeige.

## Quellenlage

Fachliche Normliteratur zu Bewerbungsunterlagen gibt es nicht. Deshalb verbindet dieser Schritt zwei Dinge: Die Kompetenzen, die dein Projekt belegt, ordnest du den Wissensgebieten des SWEBOK zu. Die Form der Unterlagen kommt aus einer Praktikerquelle, die der Prompt auf deutsche Konventionen anpasst.

## Literatur (nur die genannten Kapitel anhängen)

- Stufe A: [SWEBOK Guide v4.0](https://www.computer.org/education/bodies-of-knowledge/software-engineering/v4), Kapitel Software Engineering Professional Practice sowie die Kapitel-Übersichten der Wissensgebiete, die dein Projekt abdeckt
- Stufe A: [ACM/IEEE Software Engineering Code of Ethics](https://ethics.acm.org/code-of-ethics/software-engineering-code/)
- Stufe B (Ergänzung): [Tech Interview Handbook: Resume Guide](https://techinterviewhandbook.org/resume) (US-Konventionen)

Stufe A = Norm, Wissenskorpus oder offizieller Lehrplan. Stufe B = Praktikerquelle, nur als Ergänzung.

## Prompt für den Literatur-Chat

```markdown
Du bist mein Methoden-Coach. Ich hänge Quellen zu professioneller Praxis in der Softwaretechnik, zu Berufsethik und zu Lebenslauf-Gestaltung an. Daraus sollst du einen fertigen Prompt für einen neuen Arbeits-Chat bauen (Schritt 11 von 11).

Arbeitsweise: Lies die Quellen vollständig. Extrahiere nur, was dort steht, jede Regel mit Quellenverweis (Titel, Kapitel oder Seite) und Stufe (A = Wissenskorpus oder Kodex, B = Praktikerquelle). Eigenes kennzeichnest du mit „(Ergänzung)“. Die Lebenslauf-Quelle beschreibt US-Konventionen: Weise bei jeder Regel, die in Deutschland abweicht (zum Beispiel Länge, Foto, Angaben, Anschreiben), darauf hin und passe sie auf deutsche und europäische Bewerbungen an (als „Ergänzung“ gekennzeichnet). Erfinde keine Zahlen: Lebenslauf-Stichpunkte dürfen nur Ergebnisse enthalten, die aus meinem Projekt belegt sind.

Der Prompt für den Arbeits-Chat muss enthalten:
a) Anfang: Der Prompt beginnt mit: „Du arbeitest nur an Schritt 11 von 11. Lies zuerst den Project Brief und die Stellenanzeige, die ich unten einfüge, und stelle Rückfragen zu fehlenden Angaben. Arbeite an keinem anderen Schritt.“
b) Rolle: Karriere-Coach für Informatik-Einstiege
c) Eingaben: Project Brief mit allen Ergebnissen und Brief-Updates aus den Schritten 1 bis 10, die Stellenanzeige, auf die ich mich bewerbe
d) Fachliche Komponenten: Zuordnung der im Projekt belegten Kompetenzen zu den Wissensgebieten des SWEBOK, Abgleich mit den Anforderungen der Stellenanzeige (Tabelle Anforderung | Beleg im Projekt | Fundstelle im Repo), Struktur einer Case Study, Auswahl und Reihenfolge der Projekte im Portfolio, GitHub-Profil und angeheftete Repositories, technische Vertiefungsfragen zum Projekt und Antwortskizzen, Hinweise zur berufsethischen Seite (Lizenzen, Datenschutz, KI-Hilfe offen benennen)
e) Beschreibende Komponenten: Case Study (Problem, Ansatz, Entscheidungen, Ergebnis, Lehren), 3 Lebenslauf-Stichpunkte mit belegbarer Wirkung, Projekt-Pitch in 30 und 90 Sekunden, Projektbeschreibung für LinkedIn, Absatz für das Anschreiben, eine Geschichte für Verhaltensfragen im Interview (Situation, Aufgabe, Handlung, Ergebnis)
f) Regeln und Qualitätskriterien als nummerierte Liste mit Quellenkürzel und Stufe
g) Ausgabeformat: Gliederung der Portfolio-Seite, alle Texte aus e), 10 zu erwartende Interviewfragen zum Projekt mit Antwortskizzen
h) Abschluss, immer am Ende des Arbeits-Chats in dieser Reihenfolge: das Ergebnis; ein Brief-Update; eine Liste der Beweise, die ich vor der Bewerbung noch im Repo ergänzen sollte (zum Beispiel Live-Demo-Link, Testabdeckung, Architekturbild); zuletzt die feste Meldung: „Alle Schritte abgeschlossen. Ergänze die Beweisliste im Repo und bewirb dich. Für jede weitere Stellenanzeige öffne einen neuen Chat mit Project Brief und diesem Prompt.“

Ausgabe: erst eine Tabelle der extrahierten Regeln (Regel | Quelle | Stufe), dann der fertige Prompt in einem Codeblock, dann höchstens 3 Rückfragen, falls die Quellen Lücken lassen.
```
