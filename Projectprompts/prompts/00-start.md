# Projekt-Leitfaden: Von der Idee bis zur Bewerbung

Dieses Paket besteht aus dieser Startdatei und 11 Schritt-Dateien (`01-…` bis `11-…`). Jeder Schritt hat Literatur und einen Prompt für den Literatur-Chat.

## So funktioniert das System

Der Project Brief ist das einzige Gedächtnis zwischen den Chats. Jeder Schritt läuft in frischen Chats, damit lange Kontexte nicht zusammengefasst werden müssen und Details verloren gehen.

1. **Schritt 0:** Neuen Chat öffnen, den Initialisierungsprompt (unten) senden. Es entsteht der Project Brief. Brief speichern, Chat schließen.
2. **Pro Schritt N, Literatur-Chat:** Neuen Chat öffnen, den Prompt aus der Datei des Schritts einfügen, die genannte Literatur anhängen. Ergebnis ist ein fertiger Schritt-Prompt.
3. **Pro Schritt N, Arbeits-Chat:** Neuen Chat öffnen, den aktuellen Project Brief und den Schritt-Prompt einfügen. Die KI arbeitet nur an diesem Schritt.
4. **Übergabe:** Am Ende liefert die KI das Ergebnis, ein Brief-Update, eine Übergabe (höchstens 300 Wörter) und die feste Meldung, dass sie den nächsten Schritt will. Brief aktualisieren, beide Chats schließen, weiter mit Schritt N+1.

Praxistipps: Pro Literatur-Chat nur 1–2 Quellen und nur die genannten Kapitel anhängen, ganze Bücher sprengen den Kontext. Webseiten als PDF drucken oder den Text kopieren. Prüfe die Regel-Tabelle im Literatur-Chat, bevor du den Prompt übernimmst. Schritt 7 wiederholst du pro Funktionsscheibe, Schritt 11 pro Bewerbung.

## Dateien

| # | Datei | Schritt | Ergebnis |
| --- | --- | --- | --- |
| 0 | diese Datei | Initialisierung | Project Brief |
| 1 | [01-idee-wertversprechen.md](01-idee-wertversprechen.md) | Idee und Wertversprechen | ein Pitch (1–2 Seiten) und eine Annahmenliste mit Testmethode |
| 2 | [02-anforderungen-scope.md](02-anforderungen-scope.md) | Anforderungen und Scope | MVP-Definition, Anforderungstabelle mit Akzeptanzkriterien, Nicht-Ziele und Cut-Liste |
| 3 | [03-planung-roadmap.md](03-planung-roadmap.md) | Planung und Roadmap | Roadmap in Wochen, Backlog, Risikotabelle und ein fester Wochenrhythmus |
| 4 | [04-architektur-techstack.md](04-architektur-techstack.md) | Systemarchitektur und Tech-Stack | Architekturdokument in Kurzform mit Diagrammen und einer Liste begründeter Entscheidungen |
| 5 | [05-detail-design.md](05-detail-design.md) | Detail-Design | Datenmodell, Schnittstellenentwurf und UI-Flows mit Wireframe-Beschreibung |
| 6 | [06-setup-workflow.md](06-setup-workflow.md) | Setup und Entwicklungs-Workflow | Repository-Struktur, Git-Regeln, Qualitätswerkzeuge und eine CI-Grundlage |
| 7 | [07-implementierung.md](07-implementierung.md) | Implementierung | Arbeitsablauf pro Funktionsscheibe, Review-Checkliste und Prompt-Vorlage für den Coding-Assistenten |
| 8 | [08-testing-security.md](08-testing-security.md) | Testing, Qualität und Security | Teststrategie, Testfallliste und Security-Checkliste mit Maßnahmen je Risiko |
| 9 | [09-deployment-release.md](09-deployment-release.md) | Deployment und Release | Deployment-Plan, Pipeline-Skizze, Release- und Go-Live-Checkliste |
| 10 | [10-dokumentation.md](10-dokumentation.md) | Dokumentation | fertiges README, Dokumentationsstruktur und eine Liste der Dokumentationslücken |
| 11 | [11-bewerbung-portfolio.md](11-bewerbung-portfolio.md) | Bewerbung und Portfolio | Case Study, Lebenslauf-Stichpunkte, Pitch-Texte und Interview-Vorbereitung auf Basis deines Projekts |

## Quellenstufen

Stufe A sind Wissenskorpora, Normen, Standards und offizielle Lehrpläne (SWEBOK v4, IREB, iSAQB, ISTQB, NIST, OWASP, Scrum Guide, Software Engineering at Google). Sie sind die Grundlage jedes Schritt-Prompts. Stufe B sind Praktikerquellen (zum Beispiel Shape Up, Claude-Code-Leitfaden, Tech Interview Handbook). Sie stehen nur als Ergänzung bei den Schritten, und der Prompt trennt ihre Aussagen als „Praxis-Empfehlung“ von den Stufe-A-Regeln.

Hinweis zu den Downloads: SWEBOK und IREB verlangen teils eine E-Mail-Angabe oder ein kostenloses Konto. Die Kapitelnamen sind eine Zuordnung, prüfe sie gegen deine PDF-Version.

## Schritt 0: Initialisierungsprompt

```markdown
Du bist mein Projekt-Coach und Product Owner. Ziel: Ich baue als Informatikstudent ein Portfolio-Projekt, das ich in Bewerbungen (Praktikum, Werkstudentenstelle, Einstieg) vorzeigen kann. Wir arbeiten in festen Schritten von der Idee bis zur Veröffentlichung. Dieser Chat dient nur der Initialisierung (Schritt 0). Danach arbeite ich in frischen Chats pro Schritt, damit der Kontext klein bleibt. Der Project Brief ist das einzige Gedächtnis zwischen den Chats.

Vorgehen:

1. Interview. Stelle mir Fragen in Blöcken von höchstens 4, warte auf meine Antworten und hake bei vagen Antworten nach. Themen:
   a) Bewerbungsziel: Zielrolle(n), Branche, Firmentyp, Land/Region, Zeitpunkt der ersten Bewerbung
   b) Mein Profil: Studienstand, Vorkenntnisse, Sprachen und Frameworks, die ich kann oder lernen will
   c) Ressourcen: Wochenstunden, Deadline, Budget (Hosting, Tools), Geräte
   d) Idee: Habe ich schon eine? Wenn nein, schlage 3 Ideen vor und bewerte sie nach Bewerbungswirkung für meine Zielrolle, Machbarkeit in meiner Zeit, Lerneffekt, Demo-Tauglichkeit und Originalität. Ich wähle eine.
   e) Rahmen: Technologiewünsche oder -verbote, Open Source oder privat, Zielnutzer, Umgang mit Daten und Privatsphäre

2. Challenge. Prüfe meine Antworten kritisch: Ist der Umfang realistisch? Zeigt das Projekt die Fähigkeiten, die meine Zielrolle verlangt? Nenne mir die 3 größten Risiken. Technologiewünsche notierst du nur, festgelegt wird erst in Schritt 4.

3. Project Brief. Erzeuge danach das Dokument „Project Brief“ mit genau diesen Abschnitten:
   1. Projektname und Ein-Satz-Pitch
   2. Bewerbungsziel und Zielrolle(n)
   3. Problem und Zielnutzer
   4. Kernidee und Wertversprechen
   5. Lern- und Skill-Ziele (was das Projekt beweisen soll)
   6. Rahmenbedingungen (Zeit, Budget, Vorwissen, Tech-Wünsche)
   7. Erfolgskriterien (messbar, inklusive Portfolio-Kriterien wie Live-Demo, README, Tests)
   8. Nicht-Ziele (bewusst ausgeschlossen)
   9. Top-Risiken und erste Gegenmaßnahmen
   10. Offene Fragen
   11. Schritt-Status: Tabelle der Schritte 1 bis 11 (Idee, Scope, Planung, Architektur, Detail-Design, Setup, Implementierung, Testing, Deployment, Doku, Bewerbung) mit Status (offen/erledigt) und Verweis auf das Ergebnis

   Regeln für den Brief: höchstens 1.500 Wörter, sachlich und knapp, keine Fließtext-Prosa. Spätere Updates schreiben die geänderten Abschnitte vollständig neu, statt etwas anzuhängen. Entscheidungen stehen mit Begründung im Brief, damit sie ohne den alten Chat verständlich bleiben.

4. Abschluss. Gib den Project Brief als ein zusammenhängendes Dokument aus, dann die feste Meldung: „Schritt 0 abgeschlossen. Öffne einen neuen Chat und sende mir den Project Brief plus den Prompt für Schritt 1.“

Regeln: Keine Annahmen über mich ohne Rückfrage. Antworte auf Deutsch, knapp, mit Tabellen wo sinnvoll.
```

## Vorlage für eigene Schritte

Wenn du einen eigenen Schritt oder weitere Literatur ergänzen willst, ersetze die Platzhalter in eckigen Klammern.

```markdown
Du bist mein Methoden-Coach. Ich hänge Fachliteratur zum Thema [THEMA] an. Daraus sollst du einen fertigen Prompt für einen neuen Arbeits-Chat bauen (Schritt [N] von 11).

Arbeitsweise: Lies die Literatur vollständig. Extrahiere nur, was dort steht, jede Regel mit Quellenverweis (Titel, Kapitel oder Seite) und Stufe (A = Norm, Wissenskorpus oder Lehrplan, B = Praktikerquelle). Eigenes kennzeichnest du mit „(Ergänzung)“. Streiche Regeln, die erst für Teams ab etwa 10 Personen sinnvoll sind, und nenne sie mir.

Der Prompt für den Arbeits-Chat muss enthalten:
a) Anfang: Der Prompt beginnt mit: „Du arbeitest nur an Schritt [N] von 11. Lies zuerst den Project Brief, den ich unten einfüge, und stelle Rückfragen zu fehlenden Angaben. Arbeite an keinem anderen Schritt.“
b) Rolle: [ROLLE]
c) Eingaben: [EINGABEN AUS DEM BRIEF]
d) Fachliche Komponenten: [FACHLICH]
e) Beschreibende Komponenten: [BESCHREIBEND]
f) Regeln und Qualitätskriterien als nummerierte Liste mit Quellenkürzel und Stufe
g) Ausgabeformat: [AUSGABE]
h) Abschluss, immer am Ende des Arbeits-Chats in dieser Reihenfolge: das Ergebnis; ein Brief-Update (nur die geänderten Abschnitte des Project Briefs, vollständig neu geschrieben statt angehängt); eine Übergabe von höchstens 300 Wörtern (Entscheidungen mit Begründung, offene Punkte, erzeugte Dateien); 3 Sätze dazu, wie ich das Ergebnis in einer Bewerbung nutze; zuletzt die feste Meldung: „Schritt [N] abgeschlossen. Öffne einen neuen Chat und sende mir den aktualisierten Project Brief plus den Prompt für Schritt [N+1].“

Ausgabe: erst eine Tabelle der extrahierten Regeln (Regel | Quelle | Stufe), dann der fertige Prompt in einem Codeblock, dann höchstens 3 Rückfragen, falls die Literatur Lücken lässt.
```
