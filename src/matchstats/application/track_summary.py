"""Kennzahlen zu den Spuren eines Laufs (für Bericht und summary.json)."""

from typing import Any

from matchstats.domain.id_switch import IdSwitchCandidate
from matchstats.domain.result import RunResult
from matchstats.domain.teams import TeamsDoc, class_change_share, off_field_count
from matchstats.domain.testset import CLASSES


def summarize_id_switch_candidates(
    result: RunResult, candidates: tuple[IdSwitchCandidate, ...]
) -> dict[str, Any]:
    """Anzahl der Kandidaten für ID-Wechsel und Rate pro Spur-Minute (Summe aller Spurlängen).

    Indikator, keine Zählung echter ID-Wechsel. Ohne Spuren oder fps bleibt die Rate None.
    """
    fps = result.fps
    track_minutes = sum(len(t.points) for t in result.tracks) / fps / 60 if fps else None
    return {
        "id_switch_candidates": len(candidates),
        "track_minutes": track_minutes,
        "id_switch_candidates_per_track_minute": (
            len(candidates) / track_minutes if track_minutes else None
        ),
    }


def summarize_tracks(result: RunResult) -> dict[str, Any]:
    """Anzahl, Spuren pro Minute, mittlere Spurlänge (s), Anteil gesehener Punkte.

    Ohne Spuren (oder ohne fps) bleiben abgeleitete Werte None statt erfundener Zahlen.
    """
    tracks = result.tracks
    count = len(tracks)
    fps = result.fps
    minutes = (
        result.frame_count / fps / 60 if fps and result.frame_count else None
    )  # None: Clip-Länge unbekannt
    total_points = sum(len(t.points) for t in tracks)
    seen_points = sum(p.visible for t in tracks for p in t.points)
    return {
        "track_count": count,
        "tracks_per_minute": count / minutes if minutes else None,
        "mean_track_seconds": (
            sum(len(t.points) / fps for t in tracks) / count if count and fps else None
        ),
        "visible_share": seen_points / total_points if total_points else None,
    }


def summarize_teams(teams: TeamsDoc) -> dict[str, Any]:
    """Spuren je Klasse, ausgeschlossene und unbestimmte (zusammen alle Spuren), Wechselrate.

    `team_null_count` zählt anders als `null_track_count` die ausgeschlossenen Spuren nicht mit.
    Ohne Spur mit Klasse ist die Wechselrate None.
    """
    entries = teams.tracks
    return {
        "team_counts": {name: sum(t.label == name for t in entries) for name in CLASSES},
        "team_off_field_count": off_field_count(entries),
        "team_null_count": sum(t.label is None and not t.off_field for t in entries),
        "track_class_change_share": class_change_share(entries),
    }
