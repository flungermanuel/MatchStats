"""Rasen-Filter: Anteil grüner Pixel (HSV-Maske) im Fußstreifen einer Box.

Vorstufe der Teamzuordnung, die Personen neben dem Platz erkennen soll. Sie prüft nur die Farbe
unter den Füßen, nicht die Lage auf dem Spielfeld (dafür braucht es später eine Kalibrierung).
"""

from collections.abc import Sequence

import numpy as np

from matchstats.domain.detection import HasBox
from matchstats.domain.settings import Settings
from matchstats.domain.team_regions import ground_strip, pixel_bounds
from matchstats.infrastructure.color_space import grass_mask


class GrassGroundCheck:
    NAME = "grass-hsv"  # Teil des Cache-Schlüssels von teams.json

    def __init__(self, settings: Settings) -> None:
        self._s = settings

    def ground_shares(
        self, images: Sequence[np.ndarray], boxes: Sequence[HasBox]
    ) -> list[float | None]:
        return [self._share(image, box) for image, box in zip(images, boxes, strict=True)]

    def _share(self, image: np.ndarray, box: HasBox) -> float | None:
        """None, wenn weniger als `team_ground_min_rows` Pixelzeilen des Streifens im Bild sind."""
        s = self._s
        height, width = image.shape[:2]
        bounds = pixel_bounds(ground_strip(box, s), width, height)
        if bounds is None:
            return None
        x0, y0, x1, y1 = bounds
        if y1 - y0 < s.team_ground_min_rows:
            return None
        pixels = image[y0:y1, x0:x1].reshape(-1, 3)
        mask = grass_mask(pixels, s.team_grass_hue_range, s.team_grass_min_saturation)
        return float(np.mean(mask))
