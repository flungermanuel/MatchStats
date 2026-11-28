# 0012: Farbmerkmal K3 für die Teamzuordnung (T5c2a)

Datum: 2026-11-28. Spezifikation v1.6 (T5). Baut auf 0009 (T5a), 0010 (T5b1) und 0011 (T5c1) auf. Noch nicht an `matchstats track` angebunden zum Zeitpunkt dieser Messung; seit T5b2 ist die Teamstufe im `track`-Lauf verdrahtet (siehe `docs/architektur.md`, Abschnitt 3).

**Status:** Umgesetzt und gemessen, in der Entwicklungsschleife `/entwickeln` committet (Aufruf des Auftraggebers nach Vorlage des Versuchsergebnisses).

**Neue Basislinie:** Seit T5c2b (Notiz 0013) gilt die Messung mit Rasen-Filter als Vergleichswert. Die Zahlen dieser Notiz sind der Stand **ohne** diesen Filter.

## Was
- Das Farbmerkmal je Box wird neu berechnet (Klasse `ColorTeamClassifier`, Name **`color-lab`**, Konstante `NAME`, Teil des Cache-Schlüssels von `teams.json`):
  1. Nur der **zentrale Rumpf** der Box, von `team_torso_top` (0,18) bis `team_upper_body_fraction` (0,5) der Boxhöhe, in der mittleren `team_torso_width` (0,6) der Breite.
  2. **Rasen adaptiv:** Aus dem **Fußstreifen** (seitlich über die Box, unter den Füßen; Parameter `team_ground_strip_*`) wird die Rasenfarbe als Median der grünen Pixel bestimmt. Rumpfpixel, die in CIE-Lab näher als `team_grass_lab_distance` (0,12) daran liegen, gelten als Rasen. Diese Maske ersetzt die HSV-Maske. Gibt es im Fußstreifen zu wenig Grün, bleibt die HSV-Maske (Rückfall).
  3. Merkmal = Median der übrigen Pixel in **CIE-Lab, geteilt durch 100**.
- `team_min_cluster_distance` von 0,2 (RGB) auf **0,15 (Lab/100)**. Alte Werte in eigenen `--config`-Dateien haben damit eine andere Skala.
- Der Ausschnitt der Stufe (`crop_box`) schneidet Box **plus Fußstreifen** aus, mit einem Pixel Reserve je Seite und geradem Ursprung. Die Vorhersage auf dem Ausschnitt bleibt gleich der auf dem Ganzbild.
- Neue Module: `domain/team_regions.py` (Bildbereiche, reine Rechnung) und `infrastructure/color_space.py` (RGB nach Lab, Farbton und Sättigung; reines NumPy, kein OpenCV).
- Sechs neue Parameter (`team_torso_top`, `team_torso_width`, `team_ground_strip_side`, `team_ground_strip_top`, `team_ground_strip_bottom`, `team_grass_lab_distance`) in `domain/settings.py` und `default.toml`. Alle `team_*` sind Teil des Cache-Schlüssels.

## Warum
- **Ursache der Fehler (Messung T5a und T5c1):** Nicht-Spieler (Ordner, Bank, Rasenreste) besetzen eigene Farbgruppen. Die Rasenfarbe wird mit RGB-Median verwaschen (Schatten, Unschärfe), dadurch entstehen Mischgruppen. Die Teams sind die zwei größten Gruppen, also gewinnen die Nicht-Spieler oft die Gruppenplätze.
- Der zentrale Rumpf blendet Kopf und seitlichen Hintergrund aus. Lab trennt Farben dichter am menschlichen Sehen (helle Grautöne nahe beieinander, dunkle Farben getrennt). Der adaptive Rasen greift die tatsächliche Rasenfarbe des Videos auf, statt eines festen Farbbereichs.

## Alternativen (Testset Halbzeit 1, Gesamtgenauigkeit in %)
Versuche außerhalb des Repos, gleiche Daten:

| Variante | Gesamt |
|---|---|
| Heute (T5a, RGB, Oberkörper, HSV-Maske) | 66,1 |
| "Höhe bis 0,35" (`team_upper_body_fraction` 0,35) | 72,3 |
| Zentraler Rumpf allein | 63,5 |
| Lab allein | 76,9 |
| Adaptiver Rasen allein | 77,1 |
| Zentraler Rumpf und adaptiver Rasen | 84,8 |
| Zentraler Rumpf und Lab | 81,7 |
| **K3 (alle drei zusammen, umgesetzt)** | **93,0** |
| K3, je ein Wert geändert (Rasenabstand, Rumpfbreite, Rumpf oben und unten) | 87,8 bis 93,4 |
| Gruppenzahl 5 | 89,7 |
| Gruppenzahl 3 | 45,6 |

- **Regel "am weitesten entfernte Gruppen" verworfen:** 60,1 (ohne Filter) bzw. 63,0 (mit Filter); mit K3 ohne Wirkung.
- **Gruppenzahl 3** (45,6) ist schlechter als 5 und als 4 (Standard).

## Messung
Quelle: Messlauf des Backend-Engineers (`evaluate-teams`), hier wiedergegeben, **nicht von der Dokumentation nachgemessen**. Ergebnisse liegen in `data\ergebnis\t5c2a_h1\` (nicht im Git).

**Testset Halbzeit 1** (Basis T5a in Klammern):

| Wert | T5c2a (K3) |
|---|---|
| Genauigkeit gesamt | 93,0 % (66,1 %) |
| team_a | 97,2 % (84,4 %) |
| team_b | 94,9 % (66,9 %) |
| Torwart | 36,8 % (10,5 %); 34 von 57 Torwart-Boxen landen in team_a |
| Schiedsrichter | 89,5 % (0 %) |
| nah / fern | 96,2 % (73,1 %) / 89,8 % (59,2 %) |
| unbekannt | 5 Boxen (vorher 75) |
| clip1 / clip2 / clip3 | 90,1 / 94,8 / 93,9 % |

**Spurlauf clip1 (Handlauf, `data\ergebnis\t5c2a_clip1\`, ohne Rasen-Filter für Spuren):**

| Wert | T5b1 (run-005) | T5c2a |
|---|---|---|
| Spuren | 73 | 73 |
| team_a / team_b | 24 / 49 | 30 / 23 |
| Torwart / Schiedsrichter | 0 / 0 | 9 / 11 |
| `null` | 0 | 0 |
| Wechselrate | 45,2 % | **53,4 % (schlechter)** |

- 20 Spuren mit Torwart oder Schiedsrichter sind für ein Spiel unplausibel viele; vermutlich Nicht-Spieler. **Nicht geprüft.** Kontaktbögen liegen vor, sind aber für diesen Zwischenstand nicht bewertet.
- Laufzeit: erster Lauf 8,8 s, mit Cache 0,31 s.

## Vorbehalt (wichtig)
- **Auf demselben Testset gewählt:** Aus 8 Varianten wurde die beste auf Halbzeit 1 eines Spiels gewählt. Die 93,0 % sind darum **optimistisch**; ein zweites Spiel oder eine zweite Halbzeit fehlt.
- **Werte geraten:** Alle sechs neuen Parameter und die Gruppierung sind Startwerte ohne Herleitung.
- **Zuordnung team_a/team_b je Clip mit der Wahrheit (Orakel):** Die Gesamtzahlen gelten nur für die Messung; im echten Lauf ohne Wahrheit fehlt diese Hilfe.
- **Spurergebnis schlechter:** Auf clip1 steigt die Wechselrate (53,4 % gegenüber 45,2 %). Die Messung auf Boxen und die Messung auf Spuren widersprechen sich hier. Ursache **offen**; der Rasen-Filter für Spuren (T5c2b) ist der nächste Schritt, und die Verbesserung ist erst dann belegt.
- **Schatten und grüne Stutzen** können die Rasenschätzung stören. Nicht untersucht.
- **nan/inf bei neuen Parametern wird nicht abgelehnt** (Angabe des Leads, nicht von der Dokumentation geprüft).
- **Lab in reinem NumPy:** Abweichung zu OpenCV höchstens 0,0045 in Lab/100 (Angabe des Leads). Nicht bitgenau.
- **Alte `teams.json`** wird über den Cache-Schlüssel neu berechnet (Parameter und Klassifikatorname haben sich geändert).
- **Torwart bleibt schwach:** 36,8 %, meist in team_a. Die Torwart-Erkennung über die Gruppengröße ist nicht gelöst.
