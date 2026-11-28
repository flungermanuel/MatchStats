"""T5c2b: Rasenanteil im Fußstreifen (infrastructure/grass_ground_check.py), nur Kunstbilder.

Box 40 x 100 bei (100, y): Fußstreifen bei den Standardwerten x 80..160, y+90..y+115.
"""

import ast
from pathlib import Path

import numpy as np
import pytest

from matchstats.application.team_stage import crop_box
from matchstats.domain.detection import Detection
from matchstats.domain.settings import Settings
from test_team_crop import EDGE_BOXES, STRIP_VARIANTS, noisy_image, random_boxes

GRASS = (60, 160, 60)
RED = (200, 30, 30)
WASHED = (145, 168, 142)  # Sättigung 39: außerhalb der HSV-Maske
WIDTH, HEIGHT = 320, 200


def checker(**overrides):
    # Import erst im Test: So meldet jeder Test das fehlende Modul einzeln.
    from matchstats.infrastructure.grass_ground_check import GrassGroundCheck

    return GrassGroundCheck(Settings(**overrides))


def filled(color):
    return np.full((HEIGHT, WIDTH, 3), color, np.uint8)


def box(x=100.0, y=50.0, w=40.0, h=100.0):
    return Detection(x, y, w, h, 1.0)


def share(image, a_box, **overrides):
    return checker(**overrides).ground_shares([image], [a_box])[0]


def test_grass_ground_check_is_named_grass_hsv():
    from matchstats.infrastructure.grass_ground_check import GrassGroundCheck

    assert GrassGroundCheck.NAME == "grass-hsv"


@pytest.mark.parametrize("color, expected", [(GRASS, 1.0), (RED, 0.0), (WASHED, 0.0)])
def test_share_is_the_fraction_of_hsv_grass_pixels_in_the_ground_strip(color, expected):
    result = share(filled(color), box())

    assert result == expected and isinstance(result, float)


def test_only_pixels_inside_the_ground_strip_count():
    image = filled(GRASS)
    image[140:165, 80:160] = RED
    image[140:165, 80:100] = GRASS  # 20 von 80 Spalten

    assert share(image, box()) == 0.25


def test_share_follows_the_ground_strip_settings():
    image = filled(RED)
    image[100:200, 60:100] = GRASS
    settings = dict(
        team_ground_strip_side=1.0, team_ground_strip_top=0.5, team_ground_strip_bottom=1.5
    )

    assert share(image, box(), **settings) == pytest.approx(40 / 120)


def test_share_uses_the_grass_color_settings():
    assert share(filled(GRASS), box(), team_grass_hue_range=(0, 30)) == 0.0
    assert share(filled(WASHED), box(), team_grass_min_saturation=39) == 1.0


def test_lab_grass_distance_has_no_influence_on_the_share():
    image = filled(WASHED)
    image[140:165, 80:120] = GRASS

    assert share(image, box(), team_grass_lab_distance=0.5) == 0.5


@pytest.mark.parametrize(
    "y, min_rows, measurable",
    [
        (107, 3, True),  # 3 Zeilen unten im Bild
        (108, 3, False),  # 2 Zeilen
        (108, 2, True),
        (107, 4, False),
        (-112, 3, True),  # 3 Zeilen oben im Bild
        (-113, 3, False),
    ],
)
def test_strip_with_fewer_visible_rows_than_the_minimum_is_not_measurable(y, min_rows, measurable):
    result = share(filled(GRASS), box(y=float(y)), team_ground_min_rows=min_rows)

    assert result == (1.0 if measurable else None)


@pytest.mark.parametrize(
    "x, y",
    [(-300, 50), (700, 50), (100, -400), (100, 700), (-61, 50), (100, 110), (-500, -500)],
    ids=["links", "rechts", "oben", "unten", "links-knapp", "unten-knapp", "oben-links"],
)
def test_strip_outside_the_image_is_not_measurable(x, y):
    assert share(filled(GRASS), box(float(x), float(y))) is None


def test_small_boxes_are_measured_as_long_as_enough_rows_are_visible():
    assert share(filled(GRASS), box(w=4.0, h=20.0)) == 1.0


def test_shares_have_the_length_and_order_of_the_boxes():
    left_grass = filled(RED)
    left_grass[:, :160] = GRASS
    boxes = [box(x=40.0), box(x=240.0), box(y=700.0)]

    assert checker().ground_shares([left_grass] * 3, boxes) == [1.0, 0.0, None]
    assert checker().ground_shares([filled(RED), filled(GRASS)], [box(), box()]) == [0.0, 1.0]


def test_no_boxes_give_no_shares():
    assert checker().ground_shares([], []) == []


@pytest.mark.parametrize("overrides", STRIP_VARIANTS.values(), ids=STRIP_VARIANTS.keys())
def test_crop_and_whole_image_give_identical_ground_shares(overrides):
    image = noisy_image(seed=23)
    boxes = EDGE_BOXES + random_boxes(seed=29)
    settings = Settings(**overrides)

    crops = [crop_box(image, b, settings) for b in boxes]
    cropped = checker(**overrides).ground_shares([c[0] for c in crops], [c[1] for c in crops])
    whole = checker(**overrides).ground_shares([image] * len(boxes), boxes)

    assert cropped == whole
    assert None in whole and len({s for s in whole if s is not None}) > 30  # nicht trivial


def test_grass_mask_marks_pixels_within_hue_range_and_minimum_saturation():
    from matchstats.infrastructure.color_space import grass_mask

    pixels = np.array([GRASS, RED, WASHED, (128, 128, 128)], np.uint8)

    mask = grass_mask(pixels, (35, 85), 40)

    assert mask.dtype == bool and mask.tolist() == [True, False, False, False]
    assert grass_mask(pixels, (35, 85), 39).tolist() == [True, False, True, False]
    assert grass_mask(np.array([[0, 255, 0]], np.uint8), (60, 60), 255).tolist() == [True]


@pytest.mark.parametrize("module", ["color_team_classifier.py", "grass_ground_check.py"])
def test_classifier_and_ground_check_share_the_grass_mask(module):
    source = Path(__file__).resolve().parents[1] / "src/matchstats/infrastructure" / module
    imported = {
        alias.name
        for node in ast.walk(ast.parse(source.read_text(encoding="utf-8")))
        if isinstance(node, ast.ImportFrom)
        and node.module == "matchstats.infrastructure.color_space"
        for alias in node.names
    }

    assert "grass_mask" in imported
