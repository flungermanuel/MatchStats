"""T5c2b: Rasen-Filter in team_stage, mit Fakes an beiden Ports (Klassifikator, GroundCheck).

Die Fakes entscheiden nach der Boxgröße (bleibt beim Ausschneiden gleich): Breite -> Klasse (wie in
test_team_stage), Höhe -> Rasenanteil.
"""

import json
from dataclasses import asdict, replace

import numpy as np
import pytest

from matchstats.application.team_stage import team_stage
from matchstats.domain.settings import Settings
from matchstats.domain.teams import UNKNOWN
from matchstats.domain.testset import CLASSES
from matchstats.domain.tracking import Track
from matchstats.infrastructure.stage_files import FileStageStore
from test_team_stage import (
    FakeClassifier,
    FakeGroundCheck,
    FakeSource,
    MemoryTeamsStore,
    make_result,
    point,
    run,
    sized_track,
    track,
)

NO_VOTES = dict.fromkeys((*CLASSES, UNKNOWN), 0)
SHARE_BY_HEIGHT = {60.0: 1.0, 61.0: 0.0, 62.0: 0.5, 63.0: 0.9, 64.0: None}


def filter_off():
    return replace(Settings(), team_ground_min_share=0.0)


def ground():
    return FakeGroundCheck(lambda b: SHARE_BY_HEIGHT[b.h])


def tall(track_id, h, w=20.0):
    return sized_track(track_id, [h] * 20, w=w)


def mixed_result():
    """Spuren 2 und 4 stehen neben dem Rasen; alle liegen auf denselben Bildern."""
    return make_result(tall(1, 60.0, 20.0), tall(2, 61.0, 30.0), tall(3, 60.0, 30.0),
                       tall(4, 61.0, 20.0), tall(5, 60.0, 20.0))  # fmt: skip


def test_excluded_track_stays_in_the_list_without_label_samples_or_votes():
    doc, *_ = run(mixed_result(), ground=ground())

    assert [t.id for t in doc.tracks] == [1, 2, 3, 4, 5]
    out = doc.tracks[1]
    assert (out.label, out.uncertainty, out.samples) == (None, None, 0)
    assert out.votes == NO_VOTES
    assert (out.off_field, out.ground_share) == (True, 0.0)


def test_excluded_tracks_do_not_take_part_in_the_grouping_and_order_stays():
    _doc, _r, _s, unfiltered, _st = run(mixed_result(), settings=filter_off(), ground=ground())
    _doc, _r, _s, classifier, _st = run(mixed_result(), ground=ground())

    assert classifier.calls == 1
    assert classifier.boxes == [b for b in unfiltered.boxes if b.h != 61.0]
    assert len(classifier.boxes) == 24


def test_kept_tracks_get_their_own_predictions_after_exclusion():
    doc, *_ = run(mixed_result(), ground=ground())

    assert [t.label for t in doc.tracks] == ["team_a", None, "team_b", None, "team_a"]
    kept = [doc.tracks[i] for i in (0, 2, 4)]
    assert all(t.samples == 8 and not t.off_field and t.ground_share == 1.0 for t in kept)


def test_ground_shares_are_measured_on_the_same_samples_as_the_vote():
    result = make_result(track(1, 20.0), track(2, 30.0, x=40.0))
    check = FakeGroundCheck()

    _doc, _r, source, classifier, _st = run(result, ground=check)

    assert check.boxes == classifier.boxes
    assert len(check.boxes) == 16
    assert len(source.requested_every) == 1  # Video nur einmal gelesen


@pytest.mark.parametrize(
    "heights, share, excluded",
    [
        ([61.0, 63.0, 63.0], 0.9, False),
        ([61.0, 61.0, 63.0], 0.0, True),
        ([64.0, 64.0, 61.0], 0.0, True),  # nicht messbare Stichproben zählen nicht
        ([64.0, 64.0, 63.0], 0.9, False),
        ([61.0, 63.0], 0.45, True),
        ([62.0, 62.0, 62.0], 0.5, False),  # genau auf der Schwelle
        ([64.0, 64.0, 64.0], None, False),  # nicht messbar = behalten
    ],
)
def test_track_is_judged_by_the_median_of_its_measurable_samples(heights, share, excluded):
    doc, *_ = run(make_result(sized_track(1, heights)), ground=ground())

    entry = doc.tracks[0]
    assert entry.ground_share == share
    assert entry.off_field is excluded
    assert entry.samples == (0 if excluded else 3)


def test_limit_comes_from_the_settings():
    settings = replace(Settings(), team_ground_min_share=0.6)

    doc, *_ = run(make_result(tall(1, 62.0)), settings=settings, ground=ground())

    assert doc.tracks[0].off_field is True


def test_limit_zero_gives_the_unfiltered_result_but_still_stores_the_ground_share():
    doc, _r, _s, classifier, _st = run(mixed_result(), settings=filter_off(), ground=ground())

    assert [t.label for t in doc.tracks] == ["team_a", "team_b", "team_b", "team_a", "team_a"]
    assert all(t.samples == 8 and not t.off_field for t in doc.tracks)
    assert [t.ground_share for t in doc.tracks] == [1.0, 0.0, 1.0, 0.0, 1.0]
    assert len(classifier.boxes) == 40


def test_track_without_visible_points_has_no_ground_share_and_is_not_off_field():
    hidden = Track(2, tuple(point(f, visible=False) for f in (5, 10)))

    doc, *_ = run(make_result(tall(1, 61.0), hidden), ground=ground())

    entry = doc.tracks[1]
    assert (entry.ground_share, entry.off_field, entry.samples) == (None, False, 0)


def test_classifier_is_called_with_nothing_when_every_track_is_excluded():
    doc, _r, _s, classifier, _st = run(
        make_result(tall(1, 61.0), tall(2, 61.0, 30.0)), ground=ground()
    )

    assert (classifier.calls, classifier.boxes) == (1, [])
    assert all(t.off_field and t.label is None for t in doc.tracks)


def test_without_any_sample_nothing_is_read_measured_or_classified():
    hidden = Track(1, (point(5, visible=False),))
    check = ground()

    doc, _r, source, classifier, _st = run(make_result(hidden), ground=check)

    assert (source.requested_every, classifier.calls, check.calls) == ([], 0, 0)
    assert (doc.tracks[0].ground_share, doc.tracks[0].off_field) == (None, False)


def test_reused_result_does_not_measure_the_ground_again():
    store = MemoryTeamsStore()
    run(mixed_result(), store=store, ground=ground())
    check = ground()

    doc, reused, *_ = run(mixed_result(), store=store, ground=check)

    assert reused is True and check.calls == 0
    assert doc.tracks[1].off_field is True


def test_changed_ground_check_name_recomputes():
    store = MemoryTeamsStore()
    run(make_result(track(1)), store=store, ground_name="grass-hsv")

    doc, reused, *_ = run(make_result(track(1)), store=store, ground_name="pitch")

    assert reused is False
    assert doc.stage_params["ground_check"] == "pitch"


def test_saved_teams_file_of_version_1_is_recomputed_as_version_2(tmp_path):
    store = FileStageStore(tmp_path)
    run(mixed_result(), store=store, ground=ground())
    path = tmp_path / "teams.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["schema_version"] = 1
    for entry in raw["tracks"]:
        del entry["ground_share"], entry["off_field"]
    path.write_text(json.dumps(raw), encoding="utf-8")

    _doc, reused, source, *_ = run(mixed_result(), store=store, ground=ground())

    assert reused is False and len(source.requested_every) == 1
    assert json.loads(path.read_text(encoding="utf-8"))["schema_version"] == 2


class TwoGroundsSource(FakeSource):
    """Links Rasen, rechts grauer Untergrund."""

    frame_size = (200, 100)

    def frames(self, every: int):
        image = np.full((100, 200, 3), (128, 128, 128), np.uint8)
        image[:, :100] = (60, 160, 60)
        for index in range(0, self.frame_count, every):
            yield index, image


def test_real_ground_check_excludes_the_track_that_does_not_stand_on_grass():
    from matchstats.infrastructure.grass_ground_check import GrassGroundCheck

    result = replace(
        make_result(track(1, 20.0, x=30.0), track(2, 20.0, x=150.0)),
        settings=asdict(Settings()),
    )
    # Boxhöhe 60 bei y = 4: Fußstreifen in den Zeilen 58 bis 72.
    doc, reused = team_stage(
        result,
        TwoGroundsSource(),
        FakeClassifier(),
        "fake",
        GrassGroundCheck(Settings()),
        GrassGroundCheck.NAME,
        Settings(),
        MemoryTeamsStore(),
        {},
    )

    assert [(t.ground_share, t.off_field) for t in doc.tracks] == [(1.0, False), (0.0, True)]
