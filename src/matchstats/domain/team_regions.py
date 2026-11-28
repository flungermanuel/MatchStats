"""Bildbereiche einer Box für die Teamzuordnung (reine Rechnung, in Pixeln).

Ein Bereich ist (x0, y0, x1, y1) in Bildkoordinaten, x1/y1 ausschließlich.
"""

from matchstats.domain.detection import HasBox
from matchstats.domain.settings import Settings

Region = tuple[float, float, float, float]


def torso_region(box: HasBox, settings: Settings) -> Region:
    """Rumpf: mittlerer Teil der Breite zwischen team_torso_top und team_upper_body_fraction."""
    margin = (1.0 - settings.team_torso_width) / 2.0
    return (
        box.x + margin * box.w,
        box.y + settings.team_torso_top * box.h,
        box.x + (1.0 - margin) * box.w,
        box.y + settings.team_upper_body_fraction * box.h,
    )


def ground_strip(box: HasBox, settings: Settings) -> Region:
    """Fußstreifen: Untergrund neben und unter den Füßen (ragt über die Box hinaus)."""
    side = settings.team_ground_strip_side
    return (
        box.x - side * box.w,
        box.y + settings.team_ground_strip_top * box.h,
        box.x + (1.0 + side) * box.w,
        box.y + settings.team_ground_strip_bottom * box.h,
    )


def pixel_bounds(region: Region, width: int, height: int) -> tuple[int, int, int, int] | None:
    """Ganze Pixelgrenzen, auf das Bild gekürzt; None, wenn kein Pixel im Bild liegt.

    round(v, 6) entfernt Rechenrauschen, damit ein verschobener Bildausschnitt gleich rundet.
    """
    x0, y0, x1, y1 = (round(round(value, 6)) for value in region)
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(width, x1), min(height, y1)
    if x1 <= x0 or y1 <= y0:
        return None
    return x0, y0, x1, y1
