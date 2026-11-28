"""T5c2a: Farbmerkmal K3 (zentraler Rumpf, Lab, Rasenfarbe aus dem Fußstreifen).

Nur künstliche Bilder. Je Spieler eine Box 40 x 100; in Box-Koordinaten gilt bei den Standardwerten:
Rumpf Spalten 8 bis 31, Zeilen 18 bis 49; Fußstreifen Spalten -20 bis 59, Zeilen 90 bis 114.
"""

import numpy as np
import pytest

from matchstats.domain.detection import Detection
from matchstats.domain.settings import Settings
from matchstats.infrastructure.color_team_classifier import ColorTeamClassifier

BOX_W, BOX_H = 40, 100
CELL_W, CELL_H = 100, 150
TURF = (130, 165, 125)  # Rasen im Fußstreifen, innerhalb der HSV-Maske
WASHED = (145, 168, 142)  # verwaschener Rasen: Sättigung unter 40, in Lab nahe TURF
DARK_GREEN = (0, 90, 40)  # grünes Trikot: in der HSV-Maske, in Lab weit weg von TURF
NEUTRAL = (128, 128, 128)  # Untergrund ohne Grün
RED = (200, 30, 30)
BLUE = (30, 40, 200)
YELLOW = (230, 220, 20)
MAGENTA = (220, 20, 200)
SHORTS = (20, 20, 20)
TEAMS = [RED] * 4 + [BLUE] * 4


def scene(jerseys, ground=TURF, washed_surround=False, noise=0):
    """Spieler nebeneinander. washed_surround: im Rumpf nur 8 von 24 Spalten Trikot."""
    rng = np.random.default_rng(3)
    image = np.empty((CELL_H, CELL_W * len(jerseys), 3), np.uint8)
    image[:] = ground
    boxes = []
    for i, color in enumerate(jerseys):
        x, y = i * CELL_W + 30, 10
        patch = np.empty((BOX_H, BOX_W, 3), np.uint8)
        patch[: BOX_H // 2] = color
        patch[BOX_H // 2 :] = SHORTS
        if washed_surround:
            patch[: BOX_H // 2] = WASHED
            patch[: BOX_H // 2, 16:24] = color
        if noise:
            jitter = rng.integers(-noise, noise + 1, patch.shape)
            patch = np.clip(patch.astype(int) + jitter, 0, 255).astype(np.uint8)
        image[y : y + BOX_H, x : x + BOX_W] = patch
        boxes.append(Detection(x, y, BOX_W, BOX_H, 1.0))
    return image, boxes


def classify(image, boxes, **overrides):
    return ColorTeamClassifier(Settings(**overrides)).classify([image] * len(boxes), boxes)


def labels(predictions):
    return [p.label for p in predictions]


def assert_two_teams(result):
    assert result[:4] == [result[0]] * 4 and result[4:] == [result[4]] * 4
    assert {result[0], result[4]} == {"team_a", "team_b"}


def assert_one_group(result):
    assert len(set(result)) == 1 and result[0] is not None


def paint_turf_pixels(image, boxes, count, row):
    """Genau `count` Rasenpixel in Zeile `row` (Box-Koordinaten) je Spieler."""
    for box in boxes:
        y, x = int(box.y) + row, int(box.x)
        image[y, x : x + count] = TURF


def test_color_classifier_is_named_color_lab():
    assert ColorTeamClassifier.NAME == "color-lab"


# --- Rumpf ------------------------------------------------------------------------------


def test_side_margins_head_and_legs_have_no_influence_on_the_result():
    clean, boxes = scene(TEAMS + [YELLOW], noise=6)
    painted = clean.copy()
    for i, box in enumerate(boxes):
        x, y = int(box.x), int(box.y)
        other = (MAGENTA, YELLOW, BLUE, RED)[i % 4]
        painted[y : y + BOX_H, x : x + 8] = other  # linker Rand
        painted[y : y + BOX_H, x + 32 : x + BOX_W] = other  # rechter Rand
        painted[y : y + 18, x : x + BOX_W] = other  # Kopf
        painted[y + 50 : y + 90, x : x + BOX_W] = other  # Beine

    expected = classify(clean, boxes)

    assert_two_teams(labels(expected)[:8])
    assert classify(painted, boxes) == expected  # inklusive Konfidenz


@pytest.mark.parametrize(
    "x, y",
    [(-60, 10), (-35, 10), (230, 10), (30, -80), (30, 200), (-500, -500), (900, 900)],
    ids=["links", "links-knapp", "rechts", "oben", "unten", "weit-oben-links", "weit-unten-rechts"],
)
def test_box_whose_torso_is_outside_the_image_gives_unknown(x, y):
    # Das Bild ist voll Trikotfarbe: Eine negative Slice-Grenze fände genug Pixel.
    image = np.full((150, 200, 3), RED, np.uint8)

    result = classify(image, [Detection(x, y, BOX_W, BOX_H, 1.0)])

    assert result[0].label is None and result[0].confidence is None


# --- Rasen aus dem Fußstreifen ----------------------------------------------------------


def test_washed_test_color_is_near_the_turf_in_lab_but_outside_the_hsv_mask():
    # Voraussetzung der Tests darunter: Sättigung unter 40, Lab-Abstand zwischen 0,01 und 0,12.
    from matchstats.infrastructure.color_space import rgb_to_lab

    washed, turf = rgb_to_lab(np.array([WASHED, TURF], np.uint8))

    assert 255 * (max(WASHED) - min(WASHED)) / max(WASHED) < 40
    assert 255 * (max(TURF) - min(TURF)) / max(TURF) >= 40
    assert 0.01 < np.linalg.norm(washed - turf) < 0.12


def test_washed_out_grass_near_the_ground_color_is_discarded_from_the_torso():
    image, boxes = scene(TEAMS, washed_surround=True)

    assert_two_teams(labels(classify(image, boxes)))


def test_without_adaptive_grass_the_washed_out_grass_hides_the_jersey_colors():
    # Gegenprobe zu oben: Das verwaschene Grün liegt außerhalb der HSV-Maske.
    image, boxes = scene(TEAMS, washed_surround=True)

    assert_one_group(labels(classify(image, boxes, team_grass_lab_distance=0.0)))


def test_torso_of_only_washed_out_grass_gives_unknown():
    image, boxes = scene(TEAMS + [WASHED])

    assert classify(image, boxes)[-1].label is None
    assert classify(image, boxes, team_grass_lab_distance=0.0)[-1].label is not None


def test_grass_distance_setting_decides_how_close_to_the_ground_color_counts_as_grass():
    image, boxes = scene(TEAMS, washed_surround=True)

    # Zu eng: Der verwaschene Rasen bleibt im Merkmal.
    assert_one_group(labels(classify(image, boxes, team_grass_lab_distance=0.01)))


def test_adaptive_grass_mask_replaces_the_hsv_mask_so_a_green_jersey_survives():
    image, boxes = scene([DARK_GREEN] * 4 + [RED] * 4)

    assert_two_teams(labels(classify(image, boxes)))


def test_with_lab_distance_zero_the_hsv_mask_removes_a_green_jersey():
    image, boxes = scene([DARK_GREEN] * 4 + [RED] * 4)

    result = labels(classify(image, boxes, team_grass_lab_distance=0.0))

    assert result[:4] == [None] * 4
    assert None not in result[4:]


def test_without_green_in_the_ground_strip_the_hsv_mask_is_used():
    image, boxes = scene([DARK_GREEN] * 4 + [RED] * 4, ground=NEUTRAL)

    result = labels(classify(image, boxes))

    assert result[:4] == [None] * 4
    assert None not in result[4:]


def test_without_green_in_the_ground_strip_washed_out_grass_is_not_removed():
    image, boxes = scene(TEAMS, ground=NEUTRAL, washed_surround=True)

    assert_one_group(labels(classify(image, boxes)))


@pytest.mark.parametrize("count, adaptive", [(30, True), (29, False)])
def test_adaptive_grass_needs_at_least_team_min_pixels_green_pixels_in_the_strip(count, adaptive):
    # Der Streifen ist überwiegend grau: Die Rasenfarbe kommt nur aus den grünen Pixeln.
    image, boxes = scene(TEAMS, ground=NEUTRAL, washed_surround=True)
    paint_turf_pixels(image, boxes, count, row=105)

    result = labels(classify(image, boxes, team_min_pixels=30))

    (assert_two_teams if adaptive else assert_one_group)(result)


@pytest.mark.parametrize("row, adaptive", [(89, False), (90, True), (114, True), (115, False)])
def test_only_green_pixels_inside_the_ground_strip_define_the_ground_color(row, adaptive):
    image, boxes = scene(TEAMS, ground=NEUTRAL, washed_surround=True)
    paint_turf_pixels(image, boxes, 30, row=row)

    result = labels(classify(image, boxes, team_min_pixels=30))

    (assert_two_teams if adaptive else assert_one_group)(result)


def test_ground_strip_entirely_above_the_image_falls_back_to_the_hsv_mask():
    # Streifen bei 0 bis 0,1 der Boxhöhe, Box ragt 20 Pixel oben heraus: Der Streifen liegt ganz
    # außerhalb. Negative Slice-Grenzen läsen fälschlich fast das ganze Bild als Streifen.
    image = np.full((150, 200, 3), TURF, np.uint8)
    image[0:30, 38:62] = DARK_GREEN
    image[0:30, 138:162] = RED
    boxes = [Detection(30, -20, BOX_W, BOX_H, 1.0), Detection(130, -20, BOX_W, BOX_H, 1.0)]

    result = labels(classify(image, boxes, team_ground_strip_top=0.0, team_ground_strip_bottom=0.1))

    assert result[0] is None  # HSV-Maske entfernt das grüne Trikot
    assert result[1] is not None


# --- Lab-Merkmal ------------------------------------------------------------------------


def test_light_greys_that_are_close_in_lab_form_only_one_team():
    # In RGB (0 bis 1) 0,20 auseinander, in Lab/100 nur etwa 0,11 (unter 0,15).
    image, boxes = scene([(200, 200, 200)] * 4 + [(230, 230, 230)] * 4)

    assert_one_group(labels(classify(image, boxes)))


def test_dark_colors_that_differ_in_lab_form_two_teams():
    # Schwarz und dunkles Grau: in Lab/100 etwa 0,21 auseinander (über 0,15).
    image, boxes = scene([(0, 0, 0)] * 4 + [(50, 50, 50)] * 4)

    assert_two_teams(labels(classify(image, boxes)))
