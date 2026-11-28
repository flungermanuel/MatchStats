"""Port für die Frage "steht diese Box auf dem Spielfeld?" (Implementierung in infrastructure/)."""

from collections.abc import Sequence
from typing import Protocol

import numpy as np

from matchstats.domain.detection import HasBox


class GroundCheck(Protocol):
    def ground_shares(
        self, images: Sequence[np.ndarray], boxes: Sequence[HasBox]
    ) -> list[float | None]:
        """Anteil Spielfeld-Untergrund (0 bis 1) je Box. Box i liegt in Bild i (RGB).

        Bild i ist das ganze Bild oder ein Ausschnitt wie von `team_stage.crop_box` (enthält Box
        und Fußstreifen, soweit im Original vorhanden; Box i dann in Ausschnittkoordinaten).
        Die Rückgabe hat dieselbe Länge und Reihenfolge wie `boxes`; nicht messbare Boxen
        bekommen None (nicht 0). Leere Eingabe ergibt eine leere Liste.
        """
        ...
