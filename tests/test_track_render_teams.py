"""T5b2: Spuren in Teamfarbe (Video und Kontaktbögen). Pixel werden an sheet_*.png (PNG) geprüft."""

from dataclasses import replace

import numpy as np
import pytest

pytest.importorskip("cv2")

import cv2  # noqa: E402

from matchstats.domain.id_switch import IdSwitchCandidate  # noqa: E402
from matchstats.domain.result import RunResult  # noqa: E402
from matchstats.domain.teams import (  # noqa: E402
    UNKNOWN,
    TeamsDoc,
    TrackTeam,
    tracks_fingerprint,
)
from matchstats.domain.testset import CLASSES  # noqa: E402
from matchstats.domain.tracking import Track, TrackPoint  # noqa: E402
from matchstats.infrastructure import track_render  # noqa: E402

BLUE, RED, YELLOW = (255, 0, 0), (0, 0, 255), (0, 255, 255)  # BGR
GREY, WHITE, MAGENTA, CYAN = (128, 128, 128), (255, 255, 255), (255, 0, 255), (255, 255, 0)
BACKGROUND = 120
WIDTH, HEIGHT = 900, 240
BOX_Y, BOX_W, BOX_H = 100, 40, 80


def team(track_id, label, uncertainty=0.0, off_field=False):
    votes = dict.fromkeys((*CLASSES, UNKNOWN), 0)
    return TrackTeam(track_id, label, uncertainty, 4, votes, None, off_field)


@pytest.mark.parametrize(
    "entry, color, uncertain",
    [
        (team(1, "team_a"), BLUE, False),
        (team(1, "team_b"), RED, False),
        (team(1, "goalkeeper"), YELLOW, False),
        (team(1, "referee"), GREY, False),
        (team(1, "team_a", 0.0), BLUE, False),  # alle Stimmen einig
        (team(1, "team_a", 0.125), BLUE, True),  # schon eine abweichende Stimme
        (team(1, "team_a", 0.5), BLUE, True),
        (team(1, "team_a", 0.51), BLUE, True),
        (team(1, "referee", 0.75), GREY, True),
        (team(1, "team_b", None), RED, True),
        (team(1, None, None), WHITE, True),
        (team(1, None, 0.0), WHITE, True),  # zu wenige Stimmen
        (team(1, None, None, off_field=True), MAGENTA, True),
        (team(1, "team_a", 0.0, off_field=True), MAGENTA, True),  # off_field hat Vorrang
    ],
)
def test_team_style_gives_color_and_uncertainty_per_case(entry, color, uncertain):
    assert track_render.UNCERTAIN_ABOVE == 0.0
    assert track_render.team_style(entry) == (color, uncertain)


class Source:
    fps = 25.0
    name = "clip.mp4"
    frame_count = 3
    frame_size = (WIDTH, HEIGHT)

    def frames(self, every):
        for index in range(0, self.frame_count, every):
            yield index, np.full((HEIGHT, WIDTH, 3), BACKGROUND, np.uint8)


def box_x(track_id):
    return 100 * track_id - 40


def make_result(visible_by_id):
    tracks = tuple(
        Track(i, tuple(TrackPoint(f, box_x(i), BOX_Y, BOX_W, BOX_H, visible,
                                  0.9 if visible else None) for f in range(3)))
        for i, visible in visible_by_id.items()
    )  # fmt: skip
    return RunResult(source="clip.mp4", settings={}, tracks=tracks, fps=25.0, frame_count=3)


def make_teams(result, *entries):
    return TeamsDoc(
        "clip.mp4", 25.0, 3, (WIDTH, HEIGHT), {}, tracks_fingerprint(result.tracks), {}, "",
        tuple(entries),
    )  # fmt: skip


def render_sheet(out_dir, result, **kwargs):
    track_render.render_tracks(Source(), result, out_dir, **kwargs)
    return cv2.imread(str(out_dir / "sheet_000000.png"))


def left_edge(sheet, track_id):
    """Pixel quer über die linke Boxkante, auf halber Höhe, die nicht Hintergrund sind."""
    x = box_x(track_id)
    row = sheet[BOX_Y + BOX_H // 2, x - 5 : x + 6]
    return [tuple(int(v) for v in p) for p in row if any(p != BACKGROUND)]


CASES = {  # Spur-ID -> (Team-Eintrag, gesehen, Farbe, dick)
    1: (team(1, "team_a"), True, BLUE, True),
    2: (team(2, "team_b", 0.0), True, RED, True),
    3: (team(3, "goalkeeper", 0.51), True, YELLOW, False),
    4: (team(4, "referee"), True, GREY, True),
    5: (team(5, None, None), True, WHITE, False),
    6: (team(6, None, None, off_field=True), True, MAGENTA, False),
    7: (team(7, "team_a"), False, BLUE, False),  # unsichtbar: dünn trotz sicherer Klasse
    8: (team(8, "team_b", 0.125), True, RED, False),  # eine Stimme weicht ab
}


@pytest.fixture(scope="module")
def team_sheet(tmp_path_factory):
    result = make_result({i: case[1] for i, case in CASES.items()})
    # Reihenfolge in teams.json umgedreht: Zugeordnet wird über die ID.
    teams = make_teams(result, *[case[0] for case in reversed(CASES.values())])
    return render_sheet(tmp_path_factory.mktemp("teams"), result, teams=teams)


@pytest.mark.parametrize("track_id", CASES)
def test_contact_sheet_draws_box_in_team_color_with_thin_line_when_unsure_or_hidden(
    team_sheet, track_id
):
    _entry, _visible, color, thick = CASES[track_id]

    pixels = left_edge(team_sheet, track_id)

    assert set(pixels) == {color}
    assert (len(pixels) > 1) if thick else (len(pixels) == 1)


@pytest.mark.parametrize("track_id", CASES)
def test_contact_sheet_with_teams_keeps_the_id_label_above_the_box(team_sheet, track_id):
    x = box_x(track_id)

    above = team_sheet[BOX_Y - 22 : BOX_Y - 4, x : x + 20]

    assert np.any(above != BACKGROUND)


def _expected_sheet_without_teams(result):
    """Die Darstellung vor T5b2, Pixel für Pixel nachgezeichnet."""
    image = np.full((HEIGHT, WIDTH, 3), BACKGROUND, np.uint8)
    font = cv2.FONT_HERSHEY_SIMPLEX
    for track in result.tracks:
        p = track.points[0]
        color = track_render.color_for_id(track.id)
        top_left = (round(p.x), round(p.y))
        cv2.rectangle(image, top_left, (round(p.x + p.w), round(p.y + p.h)), color,
                      2 if p.visible else 1)  # fmt: skip
        origin = (top_left[0], max(16, top_left[1] - 4))
        cv2.putText(image, str(track.id), origin, font, 0.75, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.putText(image, str(track.id), origin, font, 0.75, color, 2, cv2.LINE_AA)
    cv2.putText(image, "t = 0.0 s", (10, 30), font, 0.9, (0, 0, 0), 4, cv2.LINE_AA)
    cv2.putText(image, "t = 0.0 s", (10, 30), font, 0.9, (255, 255, 255), 2, cv2.LINE_AA)
    return image


@pytest.mark.parametrize("kwargs", [{}, {"teams": None}], ids=["ohne-argument", "teams-none"])
def test_render_without_teams_draws_exactly_as_before(tmp_path, kwargs):
    result = make_result({1: True, 2: False, 3: True})

    sheet = render_sheet(tmp_path, result, **kwargs)

    assert np.array_equal(sheet, _expected_sheet_without_teams(result))


def test_render_rejects_teams_that_belong_to_other_tracks(tmp_path):
    result = make_result({1: True})
    teams = replace(make_teams(result, team(1, "team_a")), tracks_fingerprint="0" * 64)

    with pytest.raises(ValueError):
        track_render.render_tracks(Source(), result, tmp_path, teams=teams)


def _switch_image(out_dir, with_teams):
    first = Track(1, (TrackPoint(0, 300.0, 80.0, 40.0, 80.0, True, 0.9),))
    second = Track(2, (TrackPoint(2, 304.0, 80.0, 40.0, 80.0, True, 0.9),))
    result = RunResult("clip.mp4", {}, (first, second), fps=25.0, frame_count=3)
    candidate = IdSwitchCandidate(1, 2, end_frame=0, start_frame=2, distance_in_heights=0.05)
    teams = make_teams(result, team(1, "team_a"), team(2, "team_a")) if with_teams else None
    track_render.render_tracks(Source(), result, out_dir, (candidate,), teams=teams)
    return cv2.imread(str(out_dir / "switches" / "switch_001.png"))


def _count_near(image, color):
    return int(np.sum(np.all(np.abs(image.astype(int) - color) <= 30, axis=2)))


@pytest.mark.parametrize(
    "with_teams, marker, other", [(False, RED, CYAN), (True, CYAN, RED)], ids=["ohne", "mit"]
)
def test_switch_image_marks_the_box_red_without_teams_and_cyan_with_teams(
    tmp_path, with_teams, marker, other
):
    image = _switch_image(tmp_path, with_teams)

    assert _count_near(image, marker) > 500
    assert _count_near(image, other) == 0
