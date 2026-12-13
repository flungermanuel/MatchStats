# Schritt 8: Testing, Qualität und Security

Ergebnis dieses Schritts: Teststrategie, Testfallliste und Security-Checkliste mit Maßnahmen je Risiko.

## Ablauf

1. Neuen Literatur-Chat öffnen, den Prompt unten einfügen und die Literatur anhängen. Du erhältst einen fertigen Schritt-Prompt.
2. Neuen Arbeits-Chat öffnen, den aktuellen Project Brief und den Schritt-Prompt einfügen.
3. Am Ende meldet die KI den Schritt als abgeschlossen und liefert Brief-Update und Übergabe. Brief aktualisieren, beide Chats schließen, weiter mit Schritt 9.

## Literatur (nur die genannten Kapitel anhängen)

- Stufe A: [ISTQB CTFL Syllabus v4.0.1](https://www.istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf), Kapitel 1 bis 4 (Grundlagen, Testen im Lebenszyklus, statisches Testen, Testverfahren)
- Stufe A: [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS/raw/v5.0.0/5.0/OWASP_Application_Security_Verification_Standard_5.0.0_en.pdf), Stufe-1-Anforderungen der für dein Projekt relevanten Kapitel
- Stufe A: [OWASP Top 10:2025](https://owasp.org/Top10/2025/), alle 10 Kategorien
- Stufe A: [NIST SP 800-218 (SSDF)](https://nvlpubs.nist.gov/nistpubs/specialpublications/nist.sp.800-218.pdf), Praxisgruppe Verify (Review und Tests)

Stufe A = Norm, Wissenskorpus oder offizieller Lehrplan. Stufe B = Praktikerquelle, nur als Ergänzung.

## Prompt für den Literatur-Chat

```markdown
Du bist mein Methoden-Coach. Ich hänge Fachliteratur zu Softwaretest, Qualitätssicherung und Anwendungssicherheit an. Daraus sollst du einen fertigen Prompt für einen neuen Arbeits-Chat bauen (Schritt 8 von 11).

Arbeitsweise: Lies die Literatur vollständig. Extrahiere nur, was dort steht, jede Regel mit Quellenverweis (Titel, Kapitel oder Seite) und Stufe (A = Norm, Wissenskorpus oder Lehrplan, B = Praktikerquelle). Eigenes kennzeichnest du mit „(Ergänzung)“. Wähle aus dem ASVS nur Anforderungen der Stufe 1, die zu einem Webprojekt dieser Größe passen, und nenne mir, welche Kapitel du ausgelassen hast und warum.

Der Prompt für den Arbeits-Chat muss enthalten:
a) Anfang: Der Prompt beginnt mit: „Du arbeitest nur an Schritt 8 von 11. Lies zuerst den Project Brief, den ich unten einfüge, und stelle Rückfragen zu fehlenden Angaben. Arbeite an keinem anderen Schritt.“
b) Rolle: Test- und Security-Engineer
c) Eingaben: Project Brief inklusive Anforderungen (Schritt 2), Architektur (Schritt 4), Detail-Design (Schritt 5) und aktuellem Code-Stand
d) Fachliche Komponenten: Teststrategie (Teststufen, Testarten, Verhältnis der Tests), Testentwurfsverfahren (Äquivalenzklassen, Grenzwerte, Entscheidungstabellen), Testfälle aus den Akzeptanzkriterien ableiten, realistische Abdeckungsziele, Einbindung in CI, Bedrohungsmodell in Kurzform, Prüfung gegen jede Kategorie der OWASP Top 10:2025 mit konkreter Maßnahme, ausgewählte ASVS-Anforderungen als Prüfliste, Abhängigkeits- und Secret-Scanning, Logging und Fehlerbehandlung
e) Beschreibende Komponenten: Kurzer Testbericht, Abschnitt „Sicherheit“ für das README, Qualitätsnachweise (Abdeckung, Badges)
f) Regeln und Qualitätskriterien als nummerierte Liste mit Quellenkürzel und Stufe
g) Ausgabeformat: Teststrategie-Tabelle (Stufe | Zweck | Werkzeug | Auslöser), Testfallliste (ID | Anforderung | Verfahren | erwartetes Ergebnis), Security-Tabelle (Kategorie | Risiko im Projekt | Maßnahme | Status)
h) Abschluss, immer am Ende des Arbeits-Chats in dieser Reihenfolge: das Ergebnis; ein Brief-Update (nur die geänderten Abschnitte des Project Briefs, vollständig neu geschrieben statt angehängt); eine Übergabe von höchstens 300 Wörtern (Entscheidungen mit Begründung, offene Punkte, erzeugte Dateien); 3 Sätze dazu, wie ich das Ergebnis in einer Bewerbung nutze; zuletzt die feste Meldung: „Schritt 8 abgeschlossen. Öffne einen neuen Chat und sende mir den aktualisierten Project Brief plus den Prompt für Schritt 9.“

Ausgabe: erst eine Tabelle der extrahierten Regeln (Regel | Quelle | Stufe), dann der fertige Prompt in einem Codeblock, dann höchstens 3 Rückfragen, falls die Literatur Lücken lässt.
```
