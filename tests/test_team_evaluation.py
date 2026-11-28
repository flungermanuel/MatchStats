"""T5a (b): Messung der Teamzuordnung je Clip (rein, mit Fake-Klassifikator, ohne Dateien)."""

import numpy as np
import pytest

from matchstats.application.team_evaluation import (
    TeamEvaluationRun,
    evaluate_teams,
    select_overlay_keys,
)
from matchstats.domain.teams import UNKNOWN, TeamPrediction, accuracy, accuracy_per_class
from matchstats.domain.testset import CLASSES, LabeledBox, LabeledImage


def _image(key: str, labels: list[str], height: float = 60) -> LabeledImage:
    boxes = tuple(LabeledBox(10 + 40 * n, 10, 20, height, label) for n, label in enumerate(labels))
    return LabeledImage(key, 320, 180, boxes)


class PositionClassifier:
    """Sagt je nach Box-x voraus (x = 10 + 40 * n); `answers` je Clip-Aufruf auswechselbar.

    Merkt sich, wie viele Bilder/Boxen je Aufruf kamen: ein Aufruf = ein Clip.
    """

    def __init__(self, answers: list[dict[float, str | None]]):
        self.answers = answers  # eine Zuordnung x -> Klasse je Aufruf, in Aufrufreihenfolge
        self.calls: list[int] = []

    def classify(self, images, boxes):
        answer = self.answers[len(self.calls)]
        self.calls.append(len(boxes))
        assert len(images) == len(boxes)
        return [
            TeamPrediction(None, None) if answer[b.x] is None else TeamPrediction(answer[b.x], 0.9)
            for b in boxes
        ]


def _load(_key: str) -> np.ndarray:
    return np.zeros((180, 320, 3), dtype=np.uint8)


class KeepAll:
    """Prüfer, der jede Box als "auf Rasen" meldet."""

    def ground_shares(self, images, boxes):
        return [1.0 for _ in boxes]


TRUTH = ["team_a", "team_b", "goalkeeper"]
AS_TRUTH = {10: "team_a", 50: "team_b", 90: "goalkeeper"}
SWAPPED = {10: "team_b", 50: "team_a", 90: "goalkeeper"}


def _two_clips() -> list[LabeledImage]:
    return [_image("clip1/a.png", TRUTH), _image("clip2/a.png", TRUTH)]


def test_swapped_team_labels_in_one_clip_still_count_as_correct():
    classifier = PositionClassifier([SWAPPED, AS_TRUTH])  # Clip 1 vertauscht, Clip 2 nicht

    run = evaluate_teams(classifier, KeepAll(), 0.5, _two_clips(), _load)

    assert isinstance(run, TeamEvaluationRun)
    assert accuracy(run.confusion) == 1.0
    assert all(v == 1.0 for v in accuracy_per_class(run.confusion).values() if v is not None)


def test_best_group_mapping_per_clip_is_part_of_the_result():
    classifier = PositionClassifier([SWAPPED, AS_TRUTH])

    run = evaluate_teams(classifier, KeepAll(), 0.5, _two_clips(), _load)

    assert run.clip_mappings["clip1"]["team_a"] == "team_b"
    assert run.clip_mappings["clip1"]["team_b"] == "team_a"
    assert run.clip_mappings["clip2"]["team_a"] == "team_a"
    assert run.clip_mappings["clip1"]["goalkeeper"] == "goalkeeper"
    assert set(run.clip_mappings) == {"clip1", "clip2"}


def test_each_clip_is_classified_in_its_own_call():
    classifier = PositionClassifier([AS_TRUTH, AS_TRUTH])

    evaluate_teams(classifier, KeepAll(), 0.5, _two_clips(), _load)

    assert classifier.calls == [3, 3]  # nie beide Clips zusammen


def test_predictions_per_image_are_listed_after_mapping_in_box_order():
    classifier = PositionClassifier([SWAPPED, AS_TRUTH])

    run = evaluate_teams(classifier, KeepAll(), 0.5, _two_clips(), _load)

    assert [p.label for p in run.predictions["clip1/a.png"]] == TRUTH  # schon zurückgetauscht
    assert [p.label for p in run.predictions["clip2/a.png"]] == TRUTH


def test_unknown_predictions_are_not_correct_and_counted_separately():
    answer = {10: "team_a", 50: None, 90: "goalkeeper"}
    classifier = PositionClassifier([answer])

    run = evaluate_teams(classifier, KeepAll(), 0.5, [_image("clip1/a.png", TRUTH)], _load)

    assert run.confusion["team_b"][UNKNOWN] == 1
    assert accuracy(run.confusion) == 2 / 3
    assert run.predictions["clip1/a.png"][1].label is None


def test_near_far_tables_use_median_box_height_as_border():
    images = [_image("clip1/a.png", ["team_a"], 20), _image("clip1/b.png", ["team_a"], 100)]
    classifier = PositionClassifier([{10: "team_a"}])

    run = evaluate_teams(classifier, KeepAll(), 0.5, images, _load)

    assert run.near_far_height == 60.0
    assert sum(sum(row.values()) for row in run.confusion_near.values()) == 1
    assert sum(sum(row.values()) for row in run.confusion_far.values()) == 1
    assert sum(sum(row.values()) for row in run.confusion.values()) == 2


class SizedClassifier(PositionClassifier):
    """Wie PositionClassifier, plus Gruppengrößen (nur der Farbklassifikator hat das)."""

    def last_group_sizes(self) -> list[int]:
        return [len(self.calls) + 4, 2]  # je Aufruf (= Clip) andere Größen


def test_clip_groups_collects_group_sizes_per_clip_from_optional_method():
    classifier = SizedClassifier([AS_TRUTH, AS_TRUTH])

    run = evaluate_teams(classifier, KeepAll(), 0.5, _two_clips(), _load)

    assert run.clip_groups == {"clip1": [5, 2], "clip2": [6, 2]}


def test_clip_groups_is_empty_list_for_classifier_without_the_method():
    classifier = PositionClassifier([AS_TRUTH, AS_TRUTH])

    run = evaluate_teams(classifier, KeepAll(), 0.5, _two_clips(), _load)

    assert run.clip_groups == {"clip1": [], "clip2": []}


# --- Auswahl der Overlay-Bilder ---


def _run_with_errors(
    error_keys: set[str], keys: list[str]
) -> tuple[list[LabeledImage], TeamEvaluationRun]:
    images = [_image(k, ["team_a"]) for k in keys]
    predictions = {
        k: [TeamPrediction("team_b" if k in error_keys else "team_a", 0.9)] for k in keys
    }
    empty: dict = {}
    return images, TeamEvaluationRun(60.0, empty, empty, empty, {}, predictions)


def test_overlay_selection_takes_images_with_errors_first_and_fills_up_to_count():
    keys = [f"clip1/{i}.png" for i in range(8)]
    errors = {"clip1/5.png", "clip1/6.png", "clip1/7.png"}
    images, run = _run_with_errors(errors, keys)

    chosen = select_overlay_keys(images, run, 4)

    assert len(chosen) == 4
    assert errors <= set(chosen)


def test_overlay_selection_with_more_errors_than_count_shows_only_errors():
    keys = [f"clip1/{i}.png" for i in range(6)]
    errors = {"clip1/2.png", "clip1/3.png", "clip1/4.png"}
    images, run = _run_with_errors(errors, keys)

    chosen = select_overlay_keys(images, run, 2)

    assert len(chosen) == 2
    assert set(chosen) <= errors


def test_overlay_selection_without_errors_still_returns_count_images():
    keys = [f"clip1/{i}.png" for i in range(5)]
    images, run = _run_with_errors(set(), keys)

    assert len(select_overlay_keys(images, run, 3)) == 3


def test_overlay_selection_with_fewer_images_than_count_returns_all_without_duplicates():
    keys = ["clip1/0.png", "clip1/1.png"]
    images, run = _run_with_errors({"clip1/1.png"}, keys)

    chosen = select_overlay_keys(images, run, 6)

    assert sorted(chosen) == keys


def test_unknown_prediction_counts_as_error_for_overlay_selection():
    images = [_image("clip1/0.png", ["team_a"]), _image("clip1/1.png", ["team_a"])]
    predictions = {
        "clip1/0.png": [TeamPrediction("team_a", 0.9)],
        "clip1/1.png": [TeamPrediction(None, None)],
    }
    empty: dict = {}
    run = TeamEvaluationRun(60.0, empty, empty, empty, {}, predictions)

    assert select_overlay_keys(images, run, 1) == ["clip1/1.png"]


# --- T5c2b: Rasen-Filter in der Messung --------------------------------------------------


class ShareByX:
    """Rasenanteil nach Box-x; merkt sich (Bild, x) je geprüfter Box."""

    def __init__(self, shares: dict[float, float | None]):
        self.shares = shares
        self.seen: list[tuple[int, float]] = []

    def ground_shares(self, images, boxes):
        assert len(images) == len(boxes)
        self.seen += [(int(i[0, 0, 0]), b.x) for i, b in zip(images, boxes, strict=True)]
        return [self.shares.get(b.x, 1.0) for b in boxes]


class RecordingClassifier:
    """Klasse nach Box-x; Gruppengrößen beziehen sich wie beim Original auf den letzten Aufruf."""

    def __init__(self):
        self.calls: list[list[float]] = []

    def classify(self, images, boxes):
        assert len(images) == len(boxes)
        self.calls.append([b.x for b in boxes])
        return [TeamPrediction(AS_TRUTH[b.x], 0.9) for b in boxes]

    def last_group_sizes(self) -> list[int]:
        return [len(self.calls[-1])] if self.calls[-1] else []


def test_rejected_box_is_unknown_and_only_kept_boxes_reach_the_classifier():
    classifier = RecordingClassifier()

    run = evaluate_teams(
        classifier, ShareByX({50: 0.1}), 0.5, [_image("clip1/a.png", TRUTH)], _load
    )

    assert classifier.calls == [[10, 90]]
    assert run.predictions["clip1/a.png"] == [
        TeamPrediction("team_a", 0.9),
        TeamPrediction(None, None),
        TeamPrediction("goalkeeper", 0.9),
    ]
    assert run.confusion["team_b"][UNKNOWN] == 1
    assert accuracy(run.confusion) == 2 / 3  # verworfen zählt als falsch


def test_rejected_boxes_do_not_shift_predictions_across_images():
    images = [_image("clip1/a.png", TRUTH), _image("clip1/b.png", TRUTH)]

    run = evaluate_teams(RecordingClassifier(), ShareByX({10: 0.0}), 0.5, images, _load)

    for key in ("clip1/a.png", "clip1/b.png"):
        assert [p.label for p in run.predictions[key]] == [None, "team_b", "goalkeeper"]


def test_rejected_boxes_are_counted_per_true_class_with_all_classes_listed():
    images = _two_clips()

    run = evaluate_teams(RecordingClassifier(), ShareByX({50: 0.0, 90: 0.4}), 0.5, images, _load)

    assert run.rejected_by_class == {"team_a": 0, "team_b": 2, "goalkeeper": 2, "referee": 0}
    assert set(run.rejected_by_class) == set(CLASSES)


@pytest.mark.parametrize(
    "share, min_share, rejected",
    [(0.5, 0.5, 0), (0.49, 0.5, 1), (0.5, 0.6, 1), (None, 0.5, 0), (0.0, 0.0, 0)],
)
def test_box_is_rejected_only_if_its_share_is_measurable_and_below_the_limit(
    share, min_share, rejected
):
    run = evaluate_teams(
        RecordingClassifier(),
        ShareByX({50: share}),
        min_share,
        [_image("clip1/a.png", TRUTH)],
        _load,
    )

    assert run.rejected_by_class["team_b"] == rejected
    assert (run.predictions["clip1/a.png"][1].label is None) == bool(rejected)


def test_every_box_is_checked_in_its_own_image():
    images = [_image("clip1/a.png", TRUTH), _image("clip1/b.png", TRUTH[:2])]
    check = ShareByX({})

    def load(key):
        return np.full((180, 320, 3), 1 if key.endswith("a.png") else 2, np.uint8)

    evaluate_teams(RecordingClassifier(), check, 0.5, images, load)

    assert sorted(check.seen) == [(1, 10), (1, 50), (1, 90), (2, 10), (2, 50)]


def test_completely_rejected_clip_still_calls_classifier_and_has_empty_clip_groups():
    class RejectSecondClip:
        def ground_shares(self, images, boxes):
            return [0.0 if image[0, 0, 0] else 1.0 for image in images]

    def load(key):
        return np.full((180, 320, 3), int(key.startswith("clip2")), np.uint8)

    classifier = RecordingClassifier()

    run = evaluate_teams(classifier, RejectSecondClip(), 0.5, _two_clips(), load)

    assert classifier.calls == [[10, 50, 90], []]
    assert run.clip_groups == {"clip1": [3], "clip2": []}  # keine Reste aus clip1
    assert [p.label for p in run.predictions["clip2/a.png"]] == [None, None, None]
    assert sum(run.rejected_by_class.values()) == 3


def test_rejected_counts_default_to_zero_for_every_class():
    run = TeamEvaluationRun(None, {}, {}, {}, {}, {})

    assert run.rejected_by_class == dict.fromkeys(CLASSES, 0)
