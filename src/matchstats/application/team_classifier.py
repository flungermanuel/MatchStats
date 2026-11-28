"""Port für die Teamzuordnung (Implementierung in infrastructure/)."""

from collections.abc import Sequence
from typing import Protocol

import numpy as np

from matchstats.domain.detection import HasBox
from matchstats.domain.teams import TeamPrediction


class TeamClassifier(Protocol):
    def classify(
        self, images: Sequence[np.ndarray], boxes: Sequence[HasBox]
    ) -> list[TeamPrediction]:
        """Teamklasse je Box. Box i liegt in Bild i (RGB); dasselbe Bild darf mehrfach vorkommen.

        Bild i darf ein Ausschnitt sein, der die Box und ihren Fußstreifen enthält, soweit beide
        im Originalbild vorhanden sind; Box i ist dann in Ausschnittkoordinaten angegeben.

        Die Rückgabe hat dieselbe Länge und Reihenfolge wie `boxes`. Nicht bestimmbare Boxen
        bekommen TeamPrediction(None, None). Leere Eingabe ergibt eine leere Liste.
        """
        ...
