"""T5c2a: Umrechnung RGB nach Lab (sRGB, D65) in reinem NumPy, Werte geteilt durch 100.

Referenzwerte sind bekannte Lab-Werte der Grundfarben; es wird kein OpenCV benutzt.
"""

import ast
from pathlib import Path

import numpy as np
import pytest

INFRASTRUCTURE = Path(__file__).resolve().parents[1] / "src" / "matchstats" / "infrastructure"

REFERENCE = {
    "weiss": ((255, 255, 255), (1.0, 0.0, 0.0)),
    "schwarz": ((0, 0, 0), (0.0, 0.0, 0.0)),
    "rot": ((255, 0, 0), (0.5324, 0.8009, 0.6720)),
    "gruen": ((0, 255, 0), (0.8774, -0.8618, 0.8318)),
    "blau": ((0, 0, 255), (0.3230, 0.7919, -1.0786)),
}


def convert(pixels):
    # Import erst im Test: so meldet jeder Test das fehlende Modul einzeln.
    from matchstats.infrastructure.color_space import rgb_to_lab

    return rgb_to_lab(pixels)


@pytest.mark.parametrize("rgb, lab", REFERENCE.values(), ids=REFERENCE.keys())
def test_rgb_to_lab_matches_reference_value_divided_by_100(rgb, lab):
    result = convert(np.array([rgb], np.uint8))

    assert result[0] == pytest.approx(lab, abs=0.002)


def test_rgb_to_lab_keeps_order_and_shape_and_returns_float64():
    pixels = np.array([rgb for rgb, _ in REFERENCE.values()], np.uint8)

    result = convert(pixels)

    assert result.shape == (5, 3) and result.dtype == np.float64
    assert np.allclose(result, [lab for _, lab in REFERENCE.values()], atol=0.002, rtol=0)


def test_rgb_to_lab_reads_float_input_on_the_0_to_255_scale_too():
    pixels = np.array([[255, 0, 0], [12, 200, 99]], np.uint8)

    assert np.allclose(convert(pixels.astype(np.float64)), convert(pixels))


def test_rgb_to_lab_handles_dark_pixels_on_the_linear_branch():
    # sRGB 5 liegt auf dem linearen Teil beider Kennlinien: L = 903,3 * (5 / 255 / 12,92).
    result = convert(np.array([[5, 5, 5]], np.uint8))

    assert result[0] == pytest.approx((0.01371, 0.0, 0.0), abs=0.0005)


def test_rgb_to_lab_does_not_modify_its_input():
    pixels = np.array([[10.0, 20.0, 30.0]])

    convert(pixels)

    assert pixels.tolist() == [[10.0, 20.0, 30.0]]


def test_rgb_to_lab_of_no_pixels_is_empty():
    assert convert(np.empty((0, 3), np.uint8)).shape == (0, 3)


@pytest.mark.parametrize("module", ["color_space.py", "color_team_classifier.py"])
def test_color_modules_do_not_use_opencv(module):
    imported = set()
    for node in ast.walk(ast.parse((INFRASTRUCTURE / module).read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            imported |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add((node.module or "").split(".")[0])

    assert "cv2" not in imported
