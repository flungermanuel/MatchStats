"""T5b2: Teamzähler für summary.json (rein, application/track_summary.summarize_teams)."""

from matchstats.application import track_summary
from matchstats.domain.teams import UNKNOWN, TeamsDoc, TrackTeam
from matchstats.domain.testset import CLASSES

KEYS = {"team_counts", "team_off_field_count", "team_null_count", "track_class_change_share"}


def entry(track_id, label, other=0, off_field=False):
    """Spur mit 4 Stimmen für `label`; `other` zusätzliche Stimmen für eine andere Klasse."""
    votes = dict.fromkeys((*CLASSES, UNKNOWN), 0)
    if label is not None:
        votes[label] = 4
        votes["team_b" if label != "team_b" else "team_a"] += other
    uncertainty = None if label is None else other / (4 + other)
    return TrackTeam(track_id, label, uncertainty, 0 if off_field else 4, votes, None, off_field)


def summarize(*entries):
    doc = TeamsDoc("clip.mp4", 25.0, 100, (64, 36), {}, "ab" * 32, {}, "", tuple(entries))
    return track_summary.summarize_teams(doc)


def test_team_counts_list_all_four_classes_even_with_zero():
    result = summarize(entry(1, "team_a"), entry(2, "team_a"), entry(3, "referee"))

    assert set(result) == KEYS
    assert result["team_counts"] == {"team_a": 2, "team_b": 0, "goalkeeper": 0, "referee": 1}


def test_off_field_tracks_are_counted_apart_from_tracks_without_label():
    result = summarize(
        entry(1, None, off_field=True),
        entry(2, None, off_field=True),
        entry(3, None),
        entry(4, "team_b"),
    )

    assert result["team_off_field_count"] == 2
    assert result["team_null_count"] == 1


def test_classes_plus_null_plus_off_field_add_up_to_the_number_of_tracks():
    entries = [entry(i, label) for i, label in enumerate((*CLASSES, None, None), start=1)]
    entries.append(entry(7, None, off_field=True))

    result = summarize(*entries)

    total = sum(result["team_counts"].values())
    assert total + result["team_null_count"] + result["team_off_field_count"] == 7


def test_class_change_share_counts_labelled_tracks_with_votes_for_another_class():
    result = summarize(
        entry(1, "team_a", other=1), entry(2, "team_b"), entry(3, None, off_field=True)
    )

    assert result["track_class_change_share"] == 0.5


def test_summary_without_tracks_has_zero_counts_and_no_change_share():
    assert summarize() == {
        "team_counts": dict.fromkeys(CLASSES, 0),
        "team_off_field_count": 0,
        "team_null_count": 0,
        "track_class_change_share": None,
    }
