# matchstats in Bildern

Sieben Diagramme, vom Groben ins Feine. Wer nur zwei Minuten hat, liest 1 und 3. Stand: 16.12.2026 (nach T6). **Gestrichelt = geplant, noch nicht gebaut.** Die ausführliche Systemkarte steht in [architektur.md](architektur.md).

## 1. Was macht matchstats?

```mermaid
flowchart LR
    V(["Fußballvideo<br/>selbst gefilmt"]) --> M["matchstats<br/>läuft auf dem Laptop, ohne Grafikkarte"]
    M --> A(["Video mit markierten<br/>Spielern, Nummern, Teams"])
    M --> B(["Zahlen und Spuren<br/>als JSON-Dateien"])
    M -.-> C(["Draufsicht und Heatmap"])
    classDef plan stroke-dasharray: 5 5
    class C plan
```

## 2. Workflow: Wie wird aus einem Video ein Ergebnis?

```mermaid
flowchart TD
    S(["matchstats run clip.mp4 --out ergebnis/"]) --> D["1. Personen erkennen<br/>nur jedes 5. Bild"]
    D --> K["2. Kamerabewegung schätzen<br/>Schwenk und Zoom"]
    K --> T["3. Spuren bilden<br/>gleiche Person = gleiche ID"]
    T --> W["4. Mögliche ID-Wechsel suchen"]
    W --> F["5. Teams nach Trikotfarbe zuordnen"]
    F --> R["6. Markiertes Video zeichnen"]
    R --> Z(["Zusammenfassung mit Kennzahlen"])
    T -.-> P["Kalibrierung: Pixel zu Metern"]
    P -.-> H(["Draufsicht und Heatmap"])
    classDef plan stroke-dasharray: 5 5
    class P,H plan
```

## 3. Datenfluss: Jede Stufe hinterlässt eine Datei

Von oben nach unten: Rechtecke sind Stufen, schräge Kästen sind Dateien. Dadurch kann man nachsehen, wo ein Fehler entsteht. Im Befehl `track` werden die teuren Stufen außerdem nicht doppelt gerechnet. Kamera, Teams und Darstellung lesen zusätzlich das Video; Darstellung und Kennzahlen lesen auch `tracks.json` (Pfeile der Übersicht halber weggelassen).

```mermaid
flowchart TD
    V[("clip.mp4")]
    V --> E["Erkennung"] --> d[/"detections.json"/]
    V --> C["Kamerabewegung"] --> c[/"camera.json"/]
    d --> T["Spurbildung"]
    c --> T
    T --> t[/"tracks.json"/]
    t --> I["ID-Wechsel suchen"] --> i[/"id_switch_candidates.json"/]
    t --> M["Teams"] --> m[/"teams.json"/]
    i --> R["Darstellung"]
    m --> R
    R --> r[/"render/tracks.mp4"/]
    i --> S["Kennzahlen"]
    m --> S
    S --> s[/"summary.json"/]
```

## 4. Schichten: Wer darf wen kennen?

Die Pfeile heißen "darf benutzen". Sie zeigen nur nach innen. Ein Test prüft das automatisch (`tests/test_architecture.py`).

```mermaid
flowchart TD
    CLI["cli<br/>Befehle entgegennehmen"]
    INF["infrastructure<br/>Außenwelt: Video, Dateien, KI-Modell"]
    APP["application<br/>Ablauf der Stufen und Schnittstellen"]
    DOM["domain<br/>Datentypen und Regeln"]
    CLI --> INF
    INF --> APP
    APP --> DOM
    CLI --> APP
    CLI --> DOM
    INF --> DOM
```

## 5. UML-Klassendiagramm: Austauschbare Teile

Ein `<<Port>>` ist eine Steckdose: Er legt fest, was ein Baustein können muss. Die Klassen darunter sind die Stecker. Ein anderer Detektor lässt sich einstecken, ohne den Ablauf zu ändern.

```mermaid
classDiagram
    direction LR
    class Detector {
        <<Port>>
        +detect(image) list~Detection~
    }
    class CameraMotionEstimator {
        <<Port>>
        +estimate(images) list~CameraMotion~
    }
    class Tracker {
        <<Port>>
        +track(...)
    }
    class TeamClassifier {
        <<Port>>
        +classify(images, boxes) list~TeamPrediction~
    }
    class GroundCheck {
        <<Port>>
        +ground_shares(images, boxes) list
    }
    class FrameSource {
        <<Port>>
        +frames(every)
    }
    class StageStore {
        <<Port>>
        +load_detections()
        +save_detections(doc)
        +save_tracks(result)
    }
    class TeamsStore {
        <<Port>>
        +load_teams()
        +save_teams(doc)
    }
    class Library {
        <<Port>>
        +add_match(match)
        +import_clip(...)
        +create_run(...)
    }

    Detector <|.. RfDetrDetector
    Detector <|.. YoloDetector
    Detector <|.. TiledDetector : verpackt einen Detector
    CameraMotionEstimator <|.. OpenCvCameraMotionEstimator
    Tracker <|.. ByteTrackLikeTracker
    TeamClassifier <|.. ColorTeamClassifier
    GroundCheck <|.. GrassGroundCheck
    FrameSource <|.. OpenCvFrameSource
    StageStore <|.. FileStageStore
    TeamsStore <|.. FileStageStore
    Library <|.. FileLibrary
```

## 6. UML-Sequenzdiagramm: Wer ruft wen bei `matchstats run`?

```mermaid
sequenceDiagram
    actor N as Nutzer
    participant C as cli
    participant J as tracking_job
    participant S as Stufen (application)
    participant M as Modelle und OpenCV
    participant F as Dateien

    N->>C: matchstats run clip.mp4 --out ergebnis
    C->>J: run_video_job()
    J->>J: Einstellungen laden, Ordner prüfen
    J->>S: detect_stage()
    S->>M: Personen erkennen (RF-DETR)
    S->>F: detections.json
    J->>S: camera_stage()
    S->>M: Kamerabewegung schätzen
    S->>F: camera.json
    J->>S: track_stage()
    S->>F: tracks.json
    J->>F: id_switch_candidates.json
    J->>S: team_stage()
    S->>M: Farben und Rasen prüfen
    S->>F: teams.json
    J->>F: render/ und summary.json
    J-->>C: Zusammenfassung
    C-->>N: Meldung im Terminal
```

## 7. Datenmodell: Spiel, Clip, Lauf

Gilt für die Bibliothek (`matchstats track`). Ein neuer Lauf überschreibt den alten nicht, so lassen sich Einstellungen vergleichen.

```mermaid
classDiagram
    direction LR
    class Spiel {
        id
        name
        datum
    }
    class Clip {
        halbzeit
        fps, Größe, Länge
        Aufnahme-Profil
    }
    class Lauf {
        id (run-001)
        Einstellungen
    }
    class Spur {
        id
    }
    class Messpunkt {
        Bildnummer
        Box
        sichtbar
        Unsicherheit
    }
    Spiel "1" *-- "viele" Clip
    Clip "1" *-- "viele" Lauf
    Lauf "1" *-- "viele" Spur
    Spur "1" *-- "viele" Messpunkt
```

## Bonus: Wie das Projekt entstanden ist (AI-led)

Der Entwickler führt Regie, die KI setzt um. Vor jedem Commit müssen Tests und Linting grün sein.

```mermaid
flowchart LR
    A["Aufgabe mit<br/>Abnahmekriterium"] --> P{"Plan okay?"}
    P -- nein --> A
    P -- ja --> T["Zuerst der Test"]
    T --> U["Umsetzung"]
    U --> R["Review"]
    R --> G{"Tests und<br/>Linting grün?"}
    G -- nein --> U
    G -- ja --> E["Ergebnis ansehen<br/>und verstehen"]
    E --> C(["Commit"])
```
