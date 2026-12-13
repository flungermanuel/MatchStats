# matchstats: Arbeitsregeln für Claude Code

## Projekt
matchstats erzeugt aus eigenen Videoaufnahmen von Ligaspielen taktische Auswertungen (Positionsdaten, Heatmaps, Formation, Kompaktheit). Leitprinzip: Daten -> Erkenntnisse -> Darstellung. Bildverarbeitung (Erkennen, Tracken, Kalibrieren) machen spezialisierte Modelle; Agenten orchestrieren, prüfen und interpretieren und erkennen keine Spieler pro Bild.

Maßgebliche Dokumente (vor jeder Aufgabe die passende lesen):
- `docs/projektumfang.md`: **verbindlicher Umfang** (Portfolio-Projekt, verkleinert); gilt vor Brief und Wochenspezifikation.
- `docs/projektbrief.md`: Ziel, Architektur, Prinzipien, Roadmap.
- `docs/woche1-spezifikation.md`: aktuelle Aufgaben T0 bis T7 mit Abnahmekriterien (AK) und Messregeln.
- `docs/architektur.md`: Systemkarte (siehe unten).
Bei Widerspruch zwischen Code und Spezifikation gilt die Spezifikation. Ändere sie nicht stillschweigend: Schlage die Änderung vor und warte auf mein Ja.

## Zusammenarbeit
- Ich bin Informatikstudent (5. Semester), kein sicherer Programmierer. Das ist ein Vibe-Coding-Projekt: Ich führe Regie, du implementierst. Ich will **generierten Code lesen und verstehen lernen** (das ist ein Hauptziel des Projekts, nicht nur das Ergebnis). Ich muss verstehen, **wie die Teile zusammenwirken**, und den Code Schritt für Schritt nachvollziehen können. Ich verlasse mich zusätzlich auf Tests und sichtbare Ergebnisse. Siehe "Lernen" unten.
- Antworte auf Deutsch, kurz und verständlich. Bezeichner im Code auf Englisch, Kommentare und Doku auf Deutsch.
- Erkläre zuerst auf Architekturebene (Bausteine, Eingabe, Ausgabe, Zusammenhang), dann mit Verweis auf die Stelle im Code (Datei, Funktion, Zeilen), damit ich nachlesen kann. Zeile-für-Zeile-Erklärungen nur auf Nachfrage. Neue Begriffe oder Bibliotheken beim ersten Auftreten in ein, zwei Sätzen erklären.
- Wenn etwas unklar ist, frage nach, statt zu raten.

## Lernen (Code lesen)
- Ich will lernen, generierten Code zu lesen. Dafür gilt bei jeder Aufgabe zusätzlich:
  1. Nach der Umsetzung gibst du mir eine **Leseliste**: die 3 bis 5 wichtigsten Stellen (Datei, Funktion, Zeilenbereich), jeweils mit einer Leitfrage ("Was passiert, wenn ...?"). Eine Aufgabe gilt erst als abgeschlossen, wenn ich die Leitfragen beantworten konnte oder du sie mit mir geklärt hast.
  2. Wo es passt, lässt du mich **vor dem Lauf vorhersagen**, was herauskommt, und vergleichst danach.
  3. Hilf mir beim Üben: Fehler finden (absichtlich eingebaut, nur in Kopien), einen Test in eigenen Worten erklären, einen Parameter ändern und das Ergebnis vorhersagen.
  4. Korrigiere ehrlich, wenn meine Erklärung falsch ist. Sag, wenn du etwas selbst nicht sicher weißt.
- **Reihenfolge, bevor ich Fragen beantworte** (gilt für jede Leit-, Vorhersage- und Übungsfrage):
  1. Wir gehen zuerst **gemeinsam den betroffenen Code** durch: Du zeigst den Ausschnitt und erklärst ihn **so einfach wie für ein 5-jähriges Kind** (Alltagsbilder, kurze Sätze, ein Schritt nach dem anderen, Fachbegriffe sofort übersetzen).
  2. Erst danach stellst du die Frage, und ich beantworte sie.
  3. Dann geht es weiter zum nächsten Abschnitt.
- Einstieg: `docs/lesepfad.md` (feste Reihenfolge durch den Code mit Leitfragen).

## Qualität (ich lese mit, du bleibst verantwortlich)
Weil ich den Code nicht prüfe, bist du für seine Qualität verantwortlich:
- Halte den Code einfach: kleine Module mit einer klaren Aufgabe, Typangaben, keine unnötige Cleverness.
- Vor jedem Commit laufen alle Tests (`pytest`) und `ruff check .`. Committe nie mit roten Tests.
- Schreibe Tests so, dass ihre Namen als Anforderung lesbar sind (z. B. `test_tracker_keeps_id_when_player_is_briefly_hidden`).
- Zeige mir zusätzlich zu den Tests immer ein sichtbares Ergebnis, das ich selbst beurteilen kann (Bild, Video, Tabelle).
- Sag offen, was du nicht sicher weißt, nicht getestet hast oder nur geraten hast. Verschweige keine Schwächen.

## Ablauf pro Aufgabe
1. Aufgabe und Abnahmekriterium aus der Spezifikation in eigenen Worten zusammenfassen, Rückfragen stellen.
2. Plan vorschlagen und auf meine Bestätigung warten.
3. Zuerst den Test schreiben (er bildet das Abnahmekriterium ab), dann die Umsetzung.
4. Ergebnisse an echten Bildern zeigen (Ausgabebilder anlegen), nicht nur an Zahlen.
5. Ein Commit pro Aufgabe mit klarer Message. Keine Arbeit über die aktuelle Aufgabe hinaus.
6. Systemkarte aktualisieren und die Erklärung nach jeder Aufgabe geben (siehe unten).
7. Am Ende: kurze Entscheidungsnotiz in `docs/entscheidungen/` (Was, Warum, Alternativen), falls eine Architekturentscheidung gefallen ist.

## Systemkarte und Erklärung nach jeder Aufgabe
- Pflege `docs/architektur.md` als kurze Systemkarte (eine Seite): Bausteine und Schichten (siehe "Systemarchitektur"), Datenfluss (Eingabe -> Pipeline-Stufen -> Ausgabe), Dateiformate zwischen den Stufen, wo was im Repo liegt. Aktualisiere sie bei jeder Aufgabe, die etwas daran ändert.
- Nach jeder Aufgabe gibst du mir eine Erklärung in dieser Form, maximal etwa 10 Zeilen:
  1. Was ist neu (ein Satz).
  2. Wo sitzt es im Gesamtbild (welcher Baustein bzw. welche Schicht, was geht rein, was kommt raus).
  3. Wie prüfe ich selbst, dass es funktioniert (ein Befehl oder eine Datei zum Ansehen).
  4. Was ist bewusst noch einfach oder unvollständig.

## Team (Agenten)
Ich (Hauptsitzung) bin Lead: Ich bespreche mit dem Entwickler, zerlege Aufgaben, delegiere, prüfe die Berichte der Agenten und bin verantwortlich für das Ergebnis. Subagents in `.claude/agents/`:
- `architect` (nur lesen): prüft Plan und Schichten gegen die Spezifikation, entwirft Entscheidungsnotizen.
- `backend-engineer`: setzt in `src/` um, nachdem Plan und Test stehen.
- `frontend-engineer`: inaktiv, bis die Spezifikation eine Oberfläche vorsieht.
- `test-engineer` (nur `tests/`): schreibt zuerst den Test aus dem AK.
- `code-reviewer` (nur lesen): unabhängiges Review vor jedem Commit.
- `product-owner` (nur `docs/ideen.md`): schlägt Features vor, ändert nie die Spezifikation.
- `doc-keeper` (nur `docs/`): Systemkarte und Erklärung.
- `planner` (nur `docs/backlog.md`): plant die nächsten Aufgaben, trennt autonome Entscheidungen von Feature-Rückfragen an mich.
Skills: `/aufgabe-start <Aufgabe>` (Schritt 1 und 2 des Ablaufs), `/aufgabe-abschluss <Aufgabe>` (Review, Tests, Doku, Commit-Vorschlag) und `/entwickeln [Anzahl|Kennung]` (automatische Schleife: planner -> architect -> test-engineer -> backend-engineer -> code-reviewer -> doc-keeper -> Commit -> planner; fragt mich nur bei Feature-Rückfragen und Stopp-Gründen, committet innerhalb der Schleife ohne Einzelfreigabe, kein Push). Ein Hook (`.claude/hooks/pre_commit_check.py`) blockiert `git commit`, solange `pytest` oder `ruff check .` rot sind.
Regeln: Nur so viele Agenten aufrufen, wie die Aufgabe braucht (Kontingent). Agenten ändern keine Spezifikation und arbeiten nicht über die aktuelle Aufgabe hinaus. Der Lead meldet offen, was Agenten nicht geprüft haben.

## Modellwahl (Kontingent schonen, Claude Pro)
Standard ist **Sonnet 5.5**. Du kannst das Modell nicht selbst wechseln: Sag mir rechtzeitig und konkret Bescheid ("Wechsle jetzt mit /model auf Opus, weil ...") und sag auch, wann ich zurückwechseln kann.
- **Opus empfehlen**, wenn: eine Architekturentscheidung ansteht, die später schwer zu ändern ist (z. B. Schnittstelle des Detektors, Format der Spurdatei, Pipeline-Aufbau); ein Fehler nach zwei erfolglosen Versuchen nicht gelöst ist; eine Änderung viele Dateien (grob mehr als 5) gleichzeitig betrifft. Danach zurück auf Sonnet.
- **Haiku empfehlen**, wenn: rein mechanische Arbeit anfällt (Umbenennen, Log-Zeilen, Boilerplate, Formatierung, einfache Erklärungen).
- **Nie Fable verwenden** (läuft auf Pro nur über kostenpflichtige Credits).
- Weise mich darauf hin, wenn eine Sitzung lang wird (viele Dateien gelesen, viel Hin und Her): Dann ist `/clear` oder eine neue Sitzung für die nächste Aufgabe günstiger, und `/usage` zeigt, was das Kontingent verbraucht.
- Lies nur die Dateien, die du für die Aufgabe brauchst. Keine ganzen Verzeichnisse durchsuchen, keine großen Ausgaben (Videos, lange Logs) in die Sitzung kopieren.

## Umgebung
- Windows 11, Intel Core Ultra 7 155H, 16 GB RAM, **keine NVIDIA-GPU**: alles läuft auf der CPU (OpenVINO als Option). Kein CUDA voraussetzen, keine GPU mieten.
- Python, getrennte virtuelle Umgebung. Pfade und Befehle müssen unter Windows (PowerShell) funktionieren.
- ffmpeg ist installiert.
- Video immer **Bild für Bild** lesen, nie komplett in den Speicher laden.
- Erkennung läuft nur auf jedem N-ten Bild (Parameter `detect_every`, Start 5); das Tracking überbrückt die Lücken.
- Python 3.13 (mindestens 3.12), virtuelle Umgebung in `.venv/`.

### Befehle (PowerShell, im Projektordner)
```
py -3.13 -m venv .venv                  # einmalig: Umgebung anlegen
.venv\Scripts\Activate.ps1              # Umgebung aktivieren
pip install -e ".[dev]"                 # einmalig: Projekt und Entwicklungswerkzeuge installieren
pytest                                  # Tests
ruff check . ; ruff format .            # Linting und Formatierung
matchstats run clip.mp4 --out ergebnis/ # Verarbeitung starten
```
Vor jedem Commit müssen `pytest` und `ruff check .` grün sein.

## Systemarchitektur (verbindlich)
Das Projekt ist in Schichten gebaut, damit es sich leicht ausbauen lässt (später Weboberfläche, Dienst, Warteschlange, Agenten). Abhängigkeiten zeigen nur nach innen:

```
cli  ->  infrastructure  ->  application  ->  domain
```
| Schicht | Ordner in `src/matchstats/` | Aufgabe | Darf importieren |
|---|---|---|---|
| domain | `domain/` | Reine Datentypen und Regeln (Settings, Ergebnis, später Spur, Messung) | nur domain |
| application | `application/` | Ablauf der Pipeline, Schnittstellen (Ports) wie `Detector` | domain, application |
| infrastructure | `infrastructure/` | Außenwelt: Dateien, Video lesen, Modelle, konkrete Detektoren, Konfig laden | domain, application |
| cli | `cli.py` | Einstiegspunkt, verdrahtet die Schichten (später ersetzbar durch API/Web) | alles |

Regeln:
- Neue Funktion zuerst der richtigen Schicht zuordnen. Im Zweifel nachfragen, nicht mischen.
- Schnittstellen (Ports) liegen in `application/`, ihre Implementierungen in `infrastructure/`. Die Pipeline kennt nur die Schnittstelle, nie YOLO, RF-DETR, ffmpeg oder OpenCV.
- Jede Pipeline-Stufe ist ein eigenes Modul mit klarer Ein- und Ausgabe (Datentypen aus `domain/`) und speichert ihr Ergebnis über die Infrastruktur.
- Keine Logik in `cli.py`: nur Argumente lesen, Schichten verdrahten, Ergebnis melden.
- Keine zirkulären Imports, keine Imports "nach außen". `tests/test_architecture.py` prüft das automatisch; der Test darf nicht abgeschwächt werden.
- Importe zwischen Schichten immer absolut (`from matchstats.domain...`).
- Neue Schicht oder neues Top-Level-Paket nur nach Rücksprache mit mir, mit Eintrag in `docs/entscheidungen/`.

## Architekturregeln
- Der Detektor steht hinter einer austauschbaren Schnittstelle (YOLO ist AGPL-3.0, RF-DETR ist Apache 2.0). Kein Detektor-spezifischer Code außerhalb seiner Implementierung (`infrastructure/`); der Schichtentest prüft, dass `ultralytics` und `rfdetr` nur dort importiert werden.
- Jede Pipeline-Stufe speichert ihr Zwischenergebnis auf Platte. Kennzahlen werden später aus gespeicherten Spuren berechnet, nicht aus dem Video.
- Jede Messung hat Felder für Sichtbarkeit ("im Bild?") und Unsicherheit. Unbekannt ist nicht null: fehlende Werte werden als fehlend gespeichert, nicht als 0.
- Heatmaps und Grafiken werden deterministisch aus Daten gerendert.
- Parameter (z. B. `detect_every`, Schwellwerte, Modellname) kommen aus einer Konfiguration, nicht fest im Code.
- **Einfach zu aktualisieren und zu erweitern** ist ein Leitgedanke: Neue Stufen, Detektoren, Kennzahlen und Aufnahme-Profile kommen durch Hinzufügen dazu, nicht durch Umbau. Austauschbares steht hinter Ports, Verhalten kommt aus Konfiguration und Profil (nicht aus Fallunterscheidungen), Dateiformate haben `schema_version`, Versionen von Modellen und Bibliotheken werden im Ergebnis eines Laufs festgehalten. Der Architekt-Agent prüft das bei jedem Plan. Bremse: nur so viel Struktur, wie die aktuelle und die nächste Aufgabe sicher brauchen.
- Einfach halten: keine zusätzlichen Bibliotheken oder Abstraktionen, die die aktuelle Aufgabe nicht braucht. Bei neuen Abhängigkeiten kurz begründen und Lizenz nennen.

## Messen und Testen
- Messregeln stehen in der Spezifikation (IoU 0,5, Recall/Precision, nah/fern, ID-Wechsel). Nicht ändern, ohne zu fragen.
- Tests müssen schnell laufen und ohne die großen Videos auskommen (kleine Testdaten verwenden).
- Gemessene Werte nie schönen oder runden, ohne es zu sagen. Wenn ein Ergebnis schlecht ist, zeige es und erkläre mögliche Ursachen.

## Daten und Datenschutz
- Rohvideos, Clips, Bilder und Ergebnisse liegen in `data/` und **nie im Git** (.gitignore prüfen, bevor etwas committet wird).
- Keine Spielernamen, keine Rohvideos oder Bilder von Personen in Code, Tests, Commits oder externen Diensten.
- Keine Daten an externe Dienste schicken, ohne vorher zu fragen.

## Nicht tun
- Nicht über die aktuelle Aufgabe hinaus arbeiten (keine vorgezogenen Features aus späteren Wochen).
- Keine Dateien außerhalb des Projektordners ändern. Nichts löschen, ohne zu fragen.
- Kein `git push`, kein Force-Push, keine History-Änderungen ohne meine ausdrückliche Anweisung.
- Keine `Co-Authored-By`-Zeilen und keine Claude-Hinweise in Commit-Messages oder Pull-Requests. Der Autor bin allein ich.
- Keine Tests abschwächen oder auskommentieren, damit sie grün werden. Wenn ein Test falsch erscheint, sag es mir.