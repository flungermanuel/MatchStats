# 0013: Rasen-Filter je Spur (T5c2b)

Datum: 2026-11-28. Spezifikation v1.6 (T5). Baut auf 0012 (T5c2a, Farbmerkmal K3) auf; Basislinie für die Messung ist jetzt die Version mit Filter. Noch nicht an `matchstats track` angebunden zum Zeitpunkt dieser Messung; seit T5b2 ist die Teamstufe im `track`-Lauf verdrahtet (siehe `docs/architektur.md`, Abschnitt 3).

**Status:** Umgesetzt und gemessen. Die Grenzen unten sind Vorbehalte, keine geprüften Ergebnisse. Berichte: `data\ergebnis\t5c2b_h1\mit\` und `...\ohne\` (nicht im Git).

## Was
- **Port `GroundCheck`** (`application/ground_check.py`): liefert je Box den Rasenanteil unter den Füßen (0 bis 1) oder `null`, wenn er nicht messbar ist.
- **Umsetzung `grass-hsv`** (`infrastructure/grass_ground_check.py`, Klassenname `GrassGroundCheck`, Name im Cache-Schlüssel): Zählt im Fußstreifen die Pixel mit Rasenfarbe (HSV-Maske). Die Maske liegt als `grass_mask` in `infrastructure/color_space.py`, damit der Klassifikator dieselbe Regel nutzt.
- **Je Spur entscheidet der Median:** `team_stage` nimmt den Median der messbaren Rasenanteile der Stichproben einer Spur (`track_ground_share`). Liegt er unter `team_ground_min_share` (0,5), wird die Spur `off_field`: Klasse `null`, Stimmen zählen nicht. Ist kein Anteil messbar, wird nichts ausgeschlossen (`is_off_field` gibt dann false).
- **`evaluate-teams` filtert je Box:** Vor der Gruppierung fallen Boxen unter der Schwelle heraus. Sie gelten als unbekannt (zählen also als falsch) und werden im Bericht zusätzlich gezählt (`rejected`).
- **`teams.json` v2:** neue Felder je Spur `ground_share` und `off_field`. Eine v1-Datei wird nicht wiederverwendet, sondern neu berechnet. Der Cache-Schlüssel enthält `ground_check`.
- **Parameter** `team_ground_min_share` 0,5 (0 = aus) und `team_ground_min_rows` 3 (weniger Pixelzeilen des Streifens im Bild: Anteil gilt als nicht messbar). Beide in `default.toml` und `Settings`.
- **Prüfung:** `Settings` lehnt nan und inf bei allen `team_*`-Zahlen ab.
- **`team_report.json`:** neues Feld `rejected` (Gesamtzahl und je Klasse). Die Schema-Version bleibt 1, weil das Feld nur ergänzt wird.

## Warum
- Die Messung nach K3 (0012) zeigte: Nicht-Spieler (Ordner, Fotografen, Zuschauer am Spielfeldrand) besetzen eigene Farbgruppen und werden als Team gezählt. Sie stehen nicht auf dem Rasen, darum fehlt unter den Füßen die Rasenfarbe.
- Der Rasenanteil unter den Füßen trennt diese Personen von Feldspielern, ohne Spielfeld und Kalibrierung. Er ist ein Übergang, bis der Spielfeldfilter (Woche 2) existiert.

## Alternativen
- **Filter im Klassifikator:** nicht gewählt. Der Klassifikator sieht nur Bilder ohne Spurbezug; die Spurregel (Median über mehrere Stichproben) braucht die Spur.
- **Filter im Tracker:** nicht gewählt. Der Tracker arbeitet ohne Bildfarben; die Spurbildung wird dadurch nicht verändert.
- **Auf die Kalibrierung warten (Woche 2):** nicht gewählt. Der Spielfeldfilter ist der eigentliche Schritt, aber er braucht Kalibrierung und Schlüsselbilder, die es noch nicht gibt.
- **Regel "am weitesten entfernte Gruppen":** verworfen. Ergebnis aus 0012: 60,1 % (ohne Filter) beziehungsweise 63,0 % (mit Filter), mit K3 ohne Wirkung.

## Messung
Quelle: Messlauf des Leads, hier wiedergegeben, **nicht von der Dokumentation nachgemessen**.

**Testset Halbzeit 1, ohne / mit Filter:**

| Wert | ohne Filter | mit Filter |
|---|---|---|
| Genauigkeit gesamt | 93,0 % | 92,5 % |
| nah | 96,2 % | 95,6 % |
| fern | 89,8 % | 89,3 % |
| team_a | 97,2 % | 96,3 % |
| team_b | 94,9 % | 94,8 % |
| Torwart | 36,8 % | 36,8 % |
| Schiedsrichter | 89,5 % | 88,7 % |
| unbekannt | 5 Boxen | 15 Boxen |

Verworfen wurden 10 Boxen (team_a 5, team_b 3, Schiedsrichter 2).

**Spurlauf clip1** (`data\ergebnis\t5c2b_clip1\`): team_a 26, team_b 21, Torwart 0, Schiedsrichter 3, `null` 23 (alle `off_field`). Wechselrate **46,0 %** (23 von 50 Spuren mit Klasse), ohne Filter **53,4 %** (39 von 73). Der Nenner ist verschieden, die Zahlen sind daher nur bedingt vergleichbar. Ein Versuch mit anderen Werten ergab 27 / 20 / 3 / 23 bei 44,0 %; die Abweichung zu 46,0 % kommt allein von NumPy-Lab statt OpenCV-Lab (nachgeprüft).

**Sichtprüfung des Leads** (alle Spuren, je bis 4 Ausschnitte):
- Alle 23 ausgeschlossenen Spuren sind Nicht-Spieler (Ordner, Fotografen, Zuschauer). Darunter sind die 6, die vorher in einem Team waren (23, 26, 51, 52, 57, 70).
- Von den 50 mit Klasse sind 34 richtig (15 weiß in team_a, 16 dunkel in team_b, 3 Linienrichter als Schiedsrichter). 0 Feldspieler sind stabil falsch.
- 2 Torwart-Spuren in team_a. Keine Torwart-Spur mehr im Lauf.
- 14 Spuren sind gemischt: verschiedene Personen in einer Spur, vermutlich Tracker-ID-Wechsel oder Verdeckung.

Laufzeit 8,3 s, mit Cache 0,32 s.

## Grenzen und Vorbehalte
- **Wirkung:** Der Filter ändert nur das Team-Label. Die Spuren bleiben in `tracks.json` und `teams.json` (mit `off_field`).
- **Kein Spielfeldfilter:** Der Rasenanteil sagt nur, ob unter den Füßen Rasen liegt. Personen auf dem Rasen außerhalb des Felds (zum Beispiel Ballkinder) bleiben.
- **Blasser Rasen kann Spieler ausschließen:** Ist die Rasenfarbe blass oder der Streifen schattig, kann ein Feldspieler unter die Schwelle fallen. In der Sichtprüfung war keine der 23 ausgeschlossenen Spuren ein Feldspieler; wie oft ein Feldspieler fälschlich ausgeschlossen wird, ist nicht gemessen.
- **Keine Mindestbreite des Streifens:** Schmale oder beschnittene Streifen am Bildrand können den Anteil verzerren. Vorgesehen ist nur eine Mindestzahl an Pixelzeilen (`team_ground_min_rows`).
- **Werte geraten:** `team_ground_min_share` 0,5 und `team_ground_min_rows` 3 sind Startwerte. Sie stammen aus einer Halbzeit und einem Clip.
- **Ein Spiel, eine Halbzeit:** Die Messung gilt nur für diesen Fall.
- **Port ändert sich voraussichtlich mit der Kalibrierung:** Sobald der Spielfeldfilter (Woche 2) existiert, ist der Port `GroundCheck` ein Übergang und wird voraussichtlich ersetzt oder ergänzt.
- **Nicht an `matchstats track` angebunden** zum Zeitpunkt dieser Messung. Seit T5b2 ist die Teamstufe in `matchstats track` verdrahtet (siehe `docs/architektur.md`, Abschnitt 3); die Messung dieser Notiz gilt weiter für `evaluate-teams`. Ob sie im echten Lauf gleich ausfällt, ist **unklar**.
