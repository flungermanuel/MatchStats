"""Teamzuordnung nach Trikotfarbe (reines NumPy, deterministisch, kein scikit-learn).

Merkmal je Box:
1. Rumpf ausschneiden (mittlerer Teil der Breite, unter dem Kopf bis zur Boxmitte).
2. Rasenpixel entfernen. Grundregel ist eine HSV-Farbmaske. Liegen im Fußstreifen (neben und unter
   den Füßen) mindestens `team_min_pixels` grüne Pixel, gilt deren Median als Rasenfarbe der Box;
   dann ist im Rumpf Rasen, was in Lab näher als `team_grass_lab_distance` daran liegt, und diese
   Maske ERSETZT die HSV-Maske (Abstand 0 schaltet das ab).
3. Merkmal = Median der übrigen Pixel in CIE-Lab, geteilt durch 100.

Über alle gültigen Boxen werden die Merkmale mit einem kleinen k-Means (Startpunkte nach
"weitester Abstand", keine Zufallszahlen) gruppiert. Neue Gruppen entstehen nur, wenn ihr
Startpunkt mindestens `team_min_cluster_distance` von den vorhandenen entfernt liegt; so wird eine
einzige Trikotfarbe nicht in zwei "Teams" zerlegt.

Zuordnung der Gruppen:
- Die zwei größten Gruppen sind immer team_a (größere) und team_b, auch wenn eine davon klein ist.
  Gibt es nur eine Farbe, gibt es nur ein Team (team_a).
- Jede weitere Gruppe mit Anteil über `team_outlier_max_share` aller gültigen Boxen ist ein
  größerer Farbzweig eines Teams (z. B. hellere und dunklere Variante desselben Trikots oder
  Licht/Schatten) und wird dem Team zugeschlagen, dessen Gruppenmittelpunkt ihr am nächsten liegt
  (nie unbekannt).
- Nur weitere Gruppen mit Anteil bis `team_outlier_max_share` sind Ausreißer: die größere gilt als
  Schiedsrichter, die kleinere als Torwart; darüber hinaus bleiben Ausreißer unbekannt.
  ANNAHME, SCHWACH: Das ist geraten; Farbe allein trennt Torwart und Schiedsrichter nicht sicher
  (die Messung wählt je Clip die bessere Zuordnung).
- Rauschen: Startpunkte werden nach "weitester Abstand" gewählt, aber nur, wenn sie mindestens
  `team_min_cluster_distance` von den vorhandenen entfernt liegen. Mit `team_cluster_count` = 4
  (zwei Teams, Schiedsrichter, Torwart) bleibt so für echte Ausreißer Platz; gibt es mehr
  Ausreißergruppen als Plätze, fallen die kleinsten (Rauschen) auf "unbekannt".
Konfidenz = Abstand zur zweitnächsten Gruppe geteilt durch die Summe beider Abstände (Heuristik,
keine Wahrscheinlichkeit); bei nur einer Gruppe 1.0.
"""

from collections.abc import Sequence

import numpy as np

from matchstats.domain.detection import HasBox
from matchstats.domain.settings import Settings
from matchstats.domain.team_regions import (
    Region,
    ground_strip,
    pixel_bounds,
    torso_region,
)
from matchstats.domain.teams import TeamPrediction
from matchstats.infrastructure.color_space import hue_saturation, rgb_to_lab

# Technische Konstanten (keine Einstellungen für den Anwender).
MAX_ITERATIONS = 20
_UNKNOWN = TeamPrediction(label=None, confidence=None)


def _region_pixels(image: np.ndarray, region: Region) -> np.ndarray:
    """Pixel (N, 3) des Bereichs, soweit er im Bild liegt (sonst leer)."""
    height, width = image.shape[:2]
    bounds = pixel_bounds(region, width, height)
    if bounds is None:
        return image[:0, :0].reshape(-1, 3)
    x0, y0, x1, y1 = bounds
    return image[y0:y1, x0:x1].reshape(-1, 3)


class ColorTeamClassifier:
    NAME = "color-lab"  # Teil des Cache-Schlüssels von teams.json

    def __init__(self, settings: Settings) -> None:
        self._s = settings
        self._group_sizes: list[int] = []

    def last_group_sizes(self) -> list[int]:
        """Boxenzahl je Farbgruppe des letzten classify-Aufrufs, absteigend."""
        return list(self._group_sizes)

    def classify(
        self, images: Sequence[np.ndarray], boxes: Sequence[HasBox]
    ) -> list[TeamPrediction]:
        if len(images) != len(boxes):
            raise ValueError("images und boxes müssen gleich viele Einträge haben")
        features: list[np.ndarray] = []
        valid: list[int] = []
        for i, (image, box) in enumerate(zip(images, boxes, strict=True)):
            feature = self._feature(image, box)
            if feature is not None:
                features.append(feature)
                valid.append(i)
        result = [_UNKNOWN] * len(boxes)
        self._group_sizes = []
        if not features:
            return result
        for index, prediction in zip(valid, self._assign(np.array(features)), strict=True):
            result[index] = prediction
        return result

    def _feature(self, image: np.ndarray, box: HasBox) -> np.ndarray | None:
        """Median-Lab/100 der Nicht-Rasen-Pixel im Rumpf; None, wenn nicht bestimmbar."""
        s = self._s
        if box.h < s.team_min_box_height_px or box.w < s.team_min_box_width_px:
            return None
        pixels = _region_pixels(image, torso_region(box, s))
        lab = rgb_to_lab(pixels)
        turf = self._turf_color(image, box)
        if turf is None:
            grass = self._green_mask(pixels)
        else:
            grass = np.linalg.norm(lab - turf, axis=1) < s.team_grass_lab_distance
        kept = lab[~grass]
        if len(kept) < s.team_min_pixels:
            return None
        return np.median(kept, axis=0)

    def _turf_color(self, image: np.ndarray, box: HasBox) -> np.ndarray | None:
        """Rasenfarbe (Lab/100) aus dem Fußstreifen; None bei Abstand 0 oder zu wenig Grün."""
        s = self._s
        if s.team_grass_lab_distance <= 0:
            return None
        pixels = _region_pixels(image, ground_strip(box, s))
        green = pixels[self._green_mask(pixels)]
        if len(green) < s.team_min_pixels:
            return None
        return np.median(rgb_to_lab(green), axis=0)

    def _green_mask(self, pixels: np.ndarray) -> np.ndarray:
        """HSV-Maske: True für Pixel mit Rasen-Farbton und genug Sättigung."""
        hue, saturation = hue_saturation(pixels)
        low, high = self._s.team_grass_hue_range
        return (hue >= low) & (hue <= high) & (saturation >= self._s.team_grass_min_saturation)

    def _cluster(self, features: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Deterministisches k-Means; liefert (Mittelpunkte, Gruppennummer je Merkmal)."""
        centers = [features[np.argmin(np.linalg.norm(features - features.mean(axis=0), axis=1))]]
        while len(centers) < self._s.team_cluster_count:
            distance = np.min(
                np.linalg.norm(features[:, None] - np.array(centers)[None], axis=2), axis=1
            )
            farthest = int(np.argmax(distance))
            if distance[farthest] < self._s.team_min_cluster_distance:
                break
            centers.append(features[farthest])
        means = np.array(centers)
        assignment = np.zeros(len(features), dtype=int)
        for _ in range(MAX_ITERATIONS):
            distances = np.linalg.norm(features[:, None] - means[None], axis=2)
            assignment = np.argmin(distances, axis=1)
            new_means = np.array(
                [
                    features[assignment == k].mean(axis=0) if np.any(assignment == k) else means[k]
                    for k in range(len(means))
                ]
            )
            if np.allclose(new_means, means):
                break
            means = new_means
        distances = np.linalg.norm(features[:, None] - means[None], axis=2)
        return means, np.argmin(distances, axis=1)

    def _assign(self, features: np.ndarray) -> list[TeamPrediction]:
        means, assignment = self._cluster(features)
        count = len(means)
        sizes = np.bincount(assignment, minlength=count)
        # Größte zuerst; bei Gleichstand nach Mittelpunkt (deterministisch).
        order = sorted(range(count), key=lambda k: (-sizes[k], tuple(means[k])))
        self._group_sizes = sorted((int(s) for s in sizes if s > 0), reverse=True)
        limit = self._s.team_outlier_max_share * len(features)
        class_of: dict[int, str | None] = {k: None for k in range(count)}
        for k, name in zip(order[:2], ("team_a", "team_b"), strict=False):
            class_of[k] = name
        outliers: list[int] = []
        for k in order[2:]:
            if sizes[k] == 0:
                continue
            if sizes[k] > limit:
                # Große weitere Gruppe: nächstgelegenem Team zuschlagen (nie unbekannt).
                team_ks = order[:2]
                nearest = min(team_ks, key=lambda t: float(np.linalg.norm(means[k] - means[t])))
                class_of[k] = class_of[nearest]
            else:
                outliers.append(k)
        for k, name in zip(outliers, ("referee", "goalkeeper"), strict=False):
            class_of[k] = name

        distances = np.linalg.norm(features[:, None] - means[None], axis=2)
        predictions: list[TeamPrediction] = []
        for i, k in enumerate(assignment):
            label = class_of[int(k)]
            if label is None:
                predictions.append(_UNKNOWN)
                continue
            others = np.delete(distances[i], k)
            if others.size == 0:
                confidence = 1.0
            else:
                own, other = float(distances[i, k]), float(others.min())
                confidence = other / (own + other) if own + other > 0 else 1.0
            predictions.append(TeamPrediction(label=label, confidence=confidence))
        return predictions
