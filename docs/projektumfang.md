# Projektumfang (verbindlich ab 02.12.2026)

Dieses Dokument legt fest, was matchstats am Ende sein soll. Wo es dem Projektbrief (`projektbrief.md`) oder der Wochenspezifikation
(`woche1-spezifikation.md`) widerspricht, **gilt dieses Dokument**. Messregeln und Abnahmekriterien der Wochenspezifikation bleiben gültig, soweit sie hier nicht
gestrichen sind. Entschieden vom Entwickler am 02.12.2026.

## Ziel
Ein sauber funktionierendes **Portfolio-Projekt für Bewerbungen**, kein Produkt zum Verkaufen. Es soll zeitnah fertig werden, vorzeigbar sein
(starten, Ergebnis ansehen, Aufbau verstehen) und der Entwickler soll den Code **lesen und erklären** können.

**Das Projekt in einem Satz:** Aus einem Fußballvideo entsteht ein annotiertes Video (Spieler, IDs, Teams) und eine Draufsicht mit Heatmap.

## Gilt (in dieser Reihenfolge)
1. **Tour durch den Code** (`docs/lesepfad.md`): Der Entwickler lernt das bestehende Gerüst kennen. Danach lernt er beim Bauen: Jede Aufgabe endet mit einer Leseliste.
2. **T7 Bericht:** Kennzahlen (Erkennung, Tracking, Teams), Laufzeiten, Beispielbilder, Entscheidungsnotiz. Ehrlich mit Schwächen.
3. **Draufsicht und Heatmap:** Manuelle Kalibrierung (4 oder mehr Punkte auf einem Schlüsselbild) auf **einem** Clip, Umrechnung der Spielerpositionen in Meter, Minimap-Video und Heatmap-Bild. Kein automatisches Linienmodell.
3b. **Freiwillig (ergänzt 13.12.2026):** Team-Kennzahlen Breite, Tiefe, Schwerpunkt aus den Positionen in Metern. Fällt als Erstes weg, wenn die Zeit knapp wird.
4. **Docker und CI:** `Dockerfile`/`docker compose` für reproduzierbaren Start, GitHub Actions für Tests und Linting.
5. **Später entscheiden:** Kleine API (Upload, Jobstatus, Ergebnis) mit einem Hintergrund-Worker.
6. **Abschluss:** README mit Demo-GIF, Architekturbild, Messzahlen und Grenzen; Aufräumen der Dokumente.

## Gestrichen (steht im README nur als "Ausblick")
Web-Oberfläche, Mandanten, Rollen, Warteschlangen-Dienst, Analyse-Agenten, Ball-Erkennung, Pose-Schätzung, Re-Identification, Fine-Tuning des Detektors,
Rückennummern, Mehrspiel-Auswertung als Produktfunktion, Kennzahlen aus `docs/ideen.md` über Heatmap hinaus (Ausnahme: 3b), automatische Kalibrierung (Keypoint-Modell), PDF-Bericht, Kubernetes (höchstens später als beschriftetes Beispiel).

## Eingefroren (bleibt, wie es ist, nicht weiter ausbauen)
- Teamzuordnung: bleibt auf dem erreichten Stand. Die Genauigkeit wird im Bericht **ehrlich** genannt (inklusive gemischter Spuren).
- Bibliothek Spiel/Clip/Lauf: bleibt, nur Fehler beheben.
- Tracking-Feintuning, weitere Testsets: nur, wenn für Bericht oder Heatmap zwingend.

## Arbeitsweise
- Jede Aufgabe endet mit etwas **zum Ansehen** (Bild, Video, Tabelle) und einem **Selbsttest** für den Entwickler (ein Befehl, worauf achten), gesammelt in `docs/demo.md`.
- Aufgaben höchstens 1 bis 2 Stunden. Keine Ketten von Teilaufgaben ohne Zwischenstand.
- Jede Aufgabe liefert eine **Leseliste** (3 bis 5 Stellen im Code mit Leitfrage); siehe `CLAUDE.md`, Abschnitt "Lernen".
- Die Schleife `/entwickeln` höchstens für eine Aufgabe auf einmal, mit Bericht.
- Hört eine Verbesserung nach zwei Versuchen auf, etwas zu bringen, wird der Stand ehrlich dokumentiert und es geht weiter.

## Fertig, wenn
Bericht liegt vor, Heatmap und Minimap für einen Clip sind erzeugbar, `docker compose` startet die Pipeline, CI ist grün, README mit Demo liegt vor,
alle Tests grün, der Entwickler kann den Weg eines Videos durch den Code erklären.

## Grenzen (offen benannt)
Basislinie nur auf einem Spiel (ein zweites Spiel mit anderem Winkel ist geplant, falls Zeit bleibt). Teamzuordnung ist nicht fehlerfrei. Kalibrierung ist manuell und gilt je Clip. Der Ball fehlt.
