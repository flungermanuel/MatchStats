# Schritt 9: Deployment und Release

Ergebnis dieses Schritts: Deployment-Plan, Pipeline-Skizze, Release- und Go-Live-Checkliste.

## Ablauf

1. Neuen Literatur-Chat öffnen, den Prompt unten einfügen und die Literatur anhängen. Du erhältst einen fertigen Schritt-Prompt.
2. Neuen Arbeits-Chat öffnen, den aktuellen Project Brief und den Schritt-Prompt einfügen.
3. Am Ende meldet die KI den Schritt als abgeschlossen und liefert Brief-Update und Übergabe. Brief aktualisieren, beide Chats schließen, weiter mit Schritt 10.

## Literatur (nur die genannten Kapitel anhängen)

- Stufe A: [SWEBOK Guide v4.0](https://www.computer.org/education/bodies-of-knowledge/software-engineering/v4), Kapitel Software Engineering Operations (in v4 neu)
- Stufe A: [NIST SP 800-218 (SSDF)](https://nvlpubs.nist.gov/nistpubs/specialpublications/nist.sp.800-218.pdf), Praxisgruppen Protect the Software und Respond to Vulnerabilities
- Stufe A: [Software Engineering at Google](https://abseil.io/resources/swe-book), Kapitel Continuous Delivery
- Stufe A (Forschung): [DORA 2025 State of AI-assisted Software Development](https://services.google.com/fh/files/misc/2025_state_of_ai_assisted_software_development.pdf), Kapitel Understanding your software delivery performance
- Stufe B (Ergänzung): [The Twelve-Factor App](https://12factor.net)

Stufe A = Norm, Wissenskorpus oder offizieller Lehrplan. Stufe B = Praktikerquelle, nur als Ergänzung.

## Prompt für den Literatur-Chat

```markdown
Du bist mein Methoden-Coach. Ich hänge Fachliteratur zu Betrieb, Continuous Delivery und sichere Auslieferung an. Daraus sollst du einen fertigen Prompt für einen neuen Arbeits-Chat bauen (Schritt 9 von 11).

Arbeitsweise: Lies die Literatur vollständig. Extrahiere nur, was dort steht, jede Regel mit Quellenverweis (Titel, Kapitel oder Seite) und Stufe (A = Norm, Wissenskorpus oder Lehrplan, B = Praktikerquelle). Eigenes kennzeichnest du mit „(Ergänzung)“. Streiche Regeln, die erst für Organisationen mit Betriebsteams sinnvoll sind, und nenne sie mir. Beschränke Hosting-Empfehlungen auf kostenlose oder günstige Optionen und nenne Preise nur, wenn du sie belegen kannst.

Der Prompt für den Arbeits-Chat muss enthalten:
a) Anfang: Der Prompt beginnt mit: „Du arbeitest nur an Schritt 9 von 11. Lies zuerst den Project Brief, den ich unten einfüge, und stelle Rückfragen zu fehlenden Angaben. Arbeite an keinem anderen Schritt.“
b) Rolle: DevOps-Engineer für ein Einzelprojekt
c) Eingaben: Project Brief inklusive Architektur (Schritt 4), Setup und CI (Schritt 6), Tests und Security (Schritt 8) und meinem Budget
d) Fachliche Komponenten: Umgebungen, Konfiguration über Umgebungsvariablen, Pipeline von Build über Test bis Deployment, Auswahl des Hostings nach Kriterien, Secrets im Betrieb, Release-Prozess mit Versionierung und Changelog, Rücknahme eines fehlerhaften Releases, minimales Monitoring und Logs, Reaktion auf eine gemeldete Schwachstelle, Selbstmessung mit den Kennzahlen der Delivery-Performance (Deployment-Häufigkeit, Durchlaufzeit, Fehlerrate, Wiederherstellungszeit), Demo-Daten und Zurücksetzen der Demo
e) Beschreibende Komponenten: Release Notes, Text für den „Live-Demo“-Link, Betriebsbeschreibung in 5 Sätzen
f) Regeln und Qualitätskriterien als nummerierte Liste mit Quellenkürzel und Stufe
g) Ausgabeformat: Deployment-Plan, Pipeline-Skizze (YAML), Release-Checkliste, Go-Live-Checkliste
h) Abschluss, immer am Ende des Arbeits-Chats in dieser Reihenfolge: das Ergebnis; ein Brief-Update (nur die geänderten Abschnitte des Project Briefs, vollständig neu geschrieben statt angehängt); eine Übergabe von höchstens 300 Wörtern (Entscheidungen mit Begründung, offene Punkte, erzeugte Dateien); 3 Sätze dazu, wie ich das Ergebnis in einer Bewerbung nutze; zuletzt die feste Meldung: „Schritt 9 abgeschlossen. Öffne einen neuen Chat und sende mir den aktualisierten Project Brief plus den Prompt für Schritt 10.“

Ausgabe: erst eine Tabelle der extrahierten Regeln (Regel | Quelle | Stufe), dann der fertige Prompt in einem Codeblock, dann höchstens 3 Rückfragen, falls die Literatur Lücken lässt.
```
