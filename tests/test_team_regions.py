"""T5c2a: Rumpf-Bereich und Fußstreifen einer Box (domain/team_regions.py, reine Rechnung).

Vertrag:
- torso_region(box, settings) -> (x0, y0, x1, y1) als float, ungekürzt
- ground_strip(box, settings) -> (x0, y0, x1, y1) als float, ungekürzt
- pixel_bounds(region, width, height) -> (x0, y0, x1, y1) als int, auf das Bild gekürzt,
  gerundet mit round(round(v, 6)); None, wenn kein Pixel des Bereichs im Bild liegt.
"""

import pytest

from matchstats.domain.detection import Detection
from matchstats.domain.settings import Settings

BOX = Detection(100.0, 200.0, 40.0, 100.0, 1.0)


def regions():
    # Import erst im Test: so meldet jeder Test das fehlende Modul einzeln.
    from matchstats.domain import team_regions

    return team_regions


def test_torso_is_the_central_width_between_torso_top_and_upper_body_fraction():
    assert regions().torso_region(BOX, Settings()) == pytest.approx((108.0, 218.0, 132.0, 250.0))


def test_torso_follows_the_settings():
    settings = Settings(team_torso_top=0.1, team_upper_body_fraction=0.4, team_torso_width=1.0)

    assert regions().torso_region(BOX, settings) == pytest.approx((100.0, 210.0, 140.0, 240.0))


def test_ground_strip_reaches_sideways_and_below_the_feet():
    assert regions().ground_strip(BOX, Settings()) == pytest.approx((80.0, 290.0, 160.0, 315.0))


def test_ground_strip_follows_the_settings():
    settings = Settings(
        team_ground_strip_side=1.0, team_ground_strip_top=0.5, team_ground_strip_bottom=1.5
    )

    assert regions().ground_strip(BOX, settings) == pytest.approx((60.0, 250.0, 180.0, 350.0))


def test_regions_are_not_rounded_or_clipped():
    box = Detection(-10.3, -5.7, 21.0, 51.0, 1.0)

    strip = regions().ground_strip(box, Settings())

    assert strip == pytest.approx((-20.8, 40.2, 21.2, 52.95))


def test_pixel_bounds_round_half_to_even():
    assert regions().pixel_bounds((2.5, 3.5, 10.5, 21.5), 100, 100) == (2, 4, 10, 22)


def test_pixel_bounds_ignore_float_noise_below_six_decimals():
    # Ohne round(v, 6) würde 2.5000000001 -> 3, 3.4999999999 -> 3, 11.4999999999 -> 11 und
    # 20.5000000001 -> 21 gerundet.
    noisy = (2.5000000001, 3.4999999999, 11.4999999999, 20.5000000001)

    result = regions().pixel_bounds(noisy, 100, 100)

    assert result == (2, 4, 12, 20)
    assert all(type(value) is int for value in result)


def test_pixel_bounds_are_clipped_to_the_image():
    assert regions().pixel_bounds((-7.0, -3.0, 130.0, 90.0), 100, 60) == (0, 0, 100, 60)


@pytest.mark.parametrize(
    "region",
    [
        (-60.0, 10.0, -20.0, 30.0),  # links
        (120.0, 10.0, 150.0, 30.0),  # rechts
        (10.0, -40.0, 30.0, -5.0),  # oben
        (10.0, 70.0, 30.0, 90.0),  # unten
        (100.0, 10.0, 120.0, 30.0),  # beginnt genau am rechten Rand
        (10.0, 10.0, 10.2, 30.0),  # gerundet ohne Breite
        (10.0, 10.0, 30.0, 10.2),  # gerundet ohne Höhe
    ],
)
def test_pixel_bounds_are_none_when_nothing_of_the_region_is_inside_the_image(region):
    assert regions().pixel_bounds(region, 100, 60) is None
