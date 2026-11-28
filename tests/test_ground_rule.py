"""T5c2b: Entscheidungsregel des Rasen-Filters (rein, domain/teams.py)."""

import pytest

from matchstats.domain.teams import UNKNOWN, TeamPrediction, TrackTeam, vote_track
from matchstats.domain.testset import CLASSES

NO_VOTES = dict.fromkeys((*CLASSES, UNKNOWN), 0)


def rules():
    # Import erst im Test: So meldet jeder Test die fehlende Funktion einzeln.
    from matchstats.domain import teams

    return teams


@pytest.mark.parametrize(
    "shares, expected",
    [
        ([0.2, 0.9, 0.8], 0.8),
        ([0.2, 0.8], 0.5),
        ([None, 0.1, None, 0.9, 0.3], 0.3),
        ([0.0, 0.0, 1.0], 0.0),
        ([None, None], None),
        ([], None),
    ],
)
def test_track_ground_share_is_the_median_of_the_measurable_samples(shares, expected):
    assert rules().track_ground_share(shares) == expected


@pytest.mark.parametrize(
    "share, min_share, expected",
    [
        (0.49, 0.5, True),
        (0.5, 0.5, False),
        (0.9, 0.5, False),
        (0.0, 0.5, True),
        (0.0, 0.0, False),  # Schwelle 0 = Filter aus
        (None, 0.5, False),  # nicht messbar = behalten
        (None, 1.0, False),
        (0.99, 1.0, True),
    ],
)
def test_track_is_off_field_only_with_a_measured_share_below_the_limit(share, min_share, expected):
    assert rules().is_off_field(share, min_share) is expected


def test_off_field_track_has_no_label_no_uncertainty_no_samples_and_no_votes():
    entry = rules().off_field_track(7, 0.25)

    assert entry == TrackTeam(7, None, None, 0, NO_VOTES, ground_share=0.25, off_field=True)


def test_voted_track_is_on_the_field_and_without_ground_share_by_default():
    entry = vote_track(1, [TeamPrediction("team_a", 0.9)] * 3, 3)

    assert (entry.label, entry.ground_share, entry.off_field) == ("team_a", None, False)


def test_off_field_count_counts_only_excluded_tracks():
    teams = [
        vote_track(1, [], 3),
        rules().off_field_track(2, 0.0),
        rules().off_field_track(3, 0.1),
    ]

    assert rules().off_field_count(teams) == 2
    assert rules().off_field_count([]) == 0
