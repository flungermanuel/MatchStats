"""Stufe 4: Teamklasse je Spur (teams.json) durch Abstimmung über Stichproben.

Je Spur werden bis zu `team_samples_per_track` gesehene Punkte gewählt. Der `GroundCheck` misst je
Stichprobe den Untergrund; Spuren, deren Median unter `team_ground_min_share` liegt, werden
ausgeschlossen (sie bleiben in der Liste, ohne Klasse). Alle übrigen Boxen eines Clips gehen in
einem einzigen Aufruf an den Klassifikator (er gruppiert über die ganze Menge). Das Video wird
einmal gelesen; je Stichprobe wird nur ein Ausschnitt um Box und Fußstreifen gehalten. Kennt nur
Ports, keine Bibliotheken außer NumPy.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass, fields, replace
from typing import Any, Protocol

import numpy as np

from matchstats.application.ground_check import GroundCheck
from matchstats.application.team_classifier import TeamClassifier
from matchstats.application.tracking_stages import FrameSource, _is_reusable
from matchstats.domain.detection import Detection
from matchstats.domain.result import RunResult
from matchstats.domain.settings import Settings
from matchstats.domain.team_regions import ground_strip
from matchstats.domain.teams import (
    TeamPrediction,
    TeamsDoc,
    TrackTeam,
    is_off_field,
    off_field_track,
    select_sample_points,
    track_ground_share,
    tracks_fingerprint,
    vote_track,
)
from matchstats.domain.tracking import Track, TrackPoint

NOTE = (
    "team_a/team_b sind willkürliche Namen je Lauf; Torwart/Schiedsrichter sind über Farbe "
    "unzuverlässig (siehe T5c). Abstimmung über höchstens {n} Stichproben je Spur; "
    "Spuren mit zu wenig Rasen unter den Füßen (off_field) stimmen nicht mit; "
    "Gruppierung über die Stichproben der übrigen Spuren."
)


class TeamsStore(Protocol):
    def load_teams(self) -> TeamsDoc | None:
        """None, wenn keine (vollständige) Datei vorliegt."""
        ...

    def save_teams(self, doc: TeamsDoc) -> None: ...


def team_params(settings: Settings, classifier_name: str, ground_check_name: str) -> dict[str, Any]:
    """Alles, was teams.json bestimmt (Cache-Schlüssel), JSON-fest (Tupel als Listen)."""
    params: dict[str, Any] = {"classifier": classifier_name, "ground_check": ground_check_name}
    for field in fields(settings):
        if field.name.startswith("team_"):
            value = getattr(settings, field.name)
            params[field.name] = list(value) if isinstance(value, tuple) else value
    return params


def crop_box(image: np.ndarray, box: Detection, settings: Settings) -> tuple[np.ndarray, Detection]:
    """Ausschnitt um Box und Fußstreifen (auf die Bildgrenzen gekürzt) und die verschobene Box.

    Je Seite bleibt ein Pixel Reserve für das Runden.
    Der Ursprung ist ganzzahlig und gerade: Verschieben um eine gerade Zahl ändert weder das
    Runden auf ganze Pixel noch dessen Gleichstandsregel, also sind die Vorhersagen des
    Klassifikators auf dem Ausschnitt identisch zu denen auf dem Ganzbild.
    """
    height, width = image.shape[:2]
    strip_x0, strip_y0, strip_x1, strip_y1 = ground_strip(box, settings)
    x0 = max(0, math.floor(min(box.x, strip_x0)) - 1)
    y0 = max(0, math.floor(min(box.y, strip_y0)) - 1)
    x0 -= x0 % 2
    y0 -= y0 % 2
    x1 = max(x0, min(width, math.ceil(max(box.x + box.w, strip_x1)) + 1))
    y1 = max(y0, min(height, math.ceil(max(box.y + box.h, strip_y1)) + 1))
    # Kopie statt View: Eine View hielte das ganze Videobild im Speicher.
    return image[y0:y1, x0:x1].copy(), replace(box, x=box.x - x0, y=box.y - y0)


def team_stage(
    result: RunResult,
    source: FrameSource,
    classifier: TeamClassifier,
    classifier_name: str,
    ground_check: GroundCheck,
    ground_check_name: str,
    settings: Settings,
    store: TeamsStore,
    versions: dict[str, str],
) -> tuple[TeamsDoc, bool]:
    """Teamklasse je Spur. Liefert (Dokument, wiederverwendet?).

    Wiederverwendet wird nur bei gleichen stage_params (inkl. Verfahrensnamen), gleichem Video
    und gleichem Spur-Fingerabdruck; dann wird das Video nicht gelesen.
    """
    if result.source != source.name or result.frame_count != source.frame_count:
        raise ValueError(
            f"Spuren gehören zu {result.source!r} ({result.frame_count} Bilder), "
            f"das Video ist {source.name!r} ({source.frame_count} Bilder)"
        )
    params = team_params(settings, classifier_name, ground_check_name)
    fingerprint = tracks_fingerprint(result.tracks)
    existing = store.load_teams()
    if (
        existing is not None
        and _is_reusable(existing, source, params)
        and existing.tracks_fingerprint == fingerprint
    ):
        return existing, True

    chosen = [
        select_sample_points(t, settings.team_samples_per_track, settings.team_vote_min_box_height)
        for t in result.tracks
    ]
    samples = _read_samples(chosen, source, settings)
    teams = _judge_tracks(result.tracks, samples, classifier, ground_check, settings)
    doc = TeamsDoc(
        source=source.name,
        fps=source.fps,
        frame_count=source.frame_count,
        frame_size=source.frame_size,
        stage_params=params,
        tracks_fingerprint=fingerprint,
        versions=versions,
        note=NOTE.format(n=settings.team_samples_per_track),
        tracks=teams,
    )
    store.save_teams(doc)
    return doc, False


@dataclass(frozen=True)
class _Sample:
    track_index: int
    image: np.ndarray  # Ausschnitt um Box und Fußstreifen
    box: Detection  # Box in Ausschnittkoordinaten


def _read_samples(
    chosen: Sequence[Sequence[TrackPoint]], source: FrameSource, settings: Settings
) -> list[_Sample]:
    """Liest das Video einmal und schneidet alle Stichproben aus (in Bildreihenfolge)."""
    wanted: dict[int, list[tuple[int, TrackPoint]]] = {}  # Bildindex -> [(Spurnummer, Punkt)]
    for track_index, points in enumerate(chosen):
        for point in points:
            wanted.setdefault(point.frame, []).append((track_index, point))
    if not wanted:
        return []

    step = max(1, math.gcd(*wanted))
    last = max(wanted)
    samples: list[_Sample] = []
    for index, image in source.frames(step):
        for track_index, p in wanted.get(index, ()):
            full = Detection(p.x, p.y, p.w, p.h, p.score or 0.0)
            samples.append(_Sample(track_index, *crop_box(image, full, settings)))
        if index >= last:
            break
    return samples


def _judge_tracks(
    tracks: Sequence[Track],
    samples: Sequence[_Sample],
    classifier: TeamClassifier,
    ground_check: GroundCheck,
    settings: Settings,
) -> tuple[TrackTeam, ...]:
    """Erst Untergrund je Spur, dann ein classify-Aufruf für die übrigen, dann Abstimmung.

    Ohne jede Stichprobe wird keiner der Ports aufgerufen.
    """
    shares: list[list[float | None]] = [[] for _ in tracks]
    predictions: list[list[TeamPrediction]] = [[] for _ in tracks]
    if samples:
        measured = ground_check.ground_shares([s.image for s in samples], [s.box for s in samples])
        for sample, share in zip(samples, measured, strict=True):
            shares[sample.track_index].append(share)
    ground = [track_ground_share(values) for values in shares]
    excluded = [is_off_field(share, settings.team_ground_min_share) for share in ground]
    if samples:
        kept = [s for s in samples if not excluded[s.track_index]]
        answers = classifier.classify([s.image for s in kept], [s.box for s in kept])
        for sample, prediction in zip(kept, answers, strict=True):
            predictions[sample.track_index].append(prediction)

    entries: list[TrackTeam] = []
    for i, track in enumerate(tracks):
        if excluded[i]:
            entries.append(off_field_track(track.id, ground[i]))
        else:
            voted = vote_track(track.id, predictions[i], settings.team_min_votes)
            entries.append(replace(voted, ground_share=ground[i]))
    return tuple(entries)
