"""Farbraum-Umrechnungen für RGB-Pixel (reines NumPy)."""

import numpy as np

# sRGB (D65) nach CIE XYZ und zugehöriger Weißpunkt.
_RGB_TO_XYZ = np.array(
    [
        [0.412453, 0.357580, 0.180423],
        [0.212671, 0.715160, 0.072169],
        [0.019334, 0.119193, 0.950227],
    ]
)
_WHITE = np.array([0.950456, 1.0, 1.088754])
_SRGB_THRESHOLD = 0.04045
_LAB_THRESHOLD = 0.008856


def rgb_to_lab(pixels: np.ndarray) -> np.ndarray:
    """CIE-Lab, geteilt durch 100, für RGB-Pixel (N, 3) auf der Skala 0 bis 255."""
    rgb = pixels.astype(np.float64) / 255.0
    linear = np.where(rgb > _SRGB_THRESHOLD, ((rgb + 0.055) / 1.055) ** 2.4, rgb / 12.92)
    xyz = linear @ _RGB_TO_XYZ.T / _WHITE
    f = np.where(xyz > _LAB_THRESHOLD, np.cbrt(xyz), 7.787 * xyz + 16.0 / 116.0)
    y = xyz[:, 1]
    lightness = np.where(y > _LAB_THRESHOLD, 116.0 * f[:, 1] - 16.0, 903.3 * y)
    a = 500.0 * (f[:, 0] - f[:, 1])
    b = 200.0 * (f[:, 1] - f[:, 2])
    return np.stack([lightness, a, b], axis=1) / 100.0


def hue_saturation(pixels: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Farbton (0 bis 179, wie OpenCV) und Sättigung (0 bis 255) für RGB-Pixel (N, 3)."""
    rgb = pixels.astype(np.float64)
    maximum = rgb.max(axis=1)
    delta = maximum - rgb.min(axis=1)
    safe_delta = np.where(delta == 0, 1.0, delta)
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    hue = np.where(
        maximum == r,
        ((g - b) / safe_delta) % 6,
        np.where(maximum == g, (b - r) / safe_delta + 2, (r - g) / safe_delta + 4),
    )
    hue = np.where(delta == 0, 0.0, hue * 30.0)
    saturation = np.where(maximum == 0, 0.0, 255.0 * delta / np.where(maximum == 0, 1.0, maximum))
    return hue, saturation


def grass_mask(pixels: np.ndarray, hue_range: tuple[int, int], min_saturation: int) -> np.ndarray:
    """HSV-Maske: True für RGB-Pixel (N, 3) mit Rasen-Farbton und genug Sättigung."""
    hue, saturation = hue_saturation(pixels)
    low, high = hue_range
    return (hue >= low) & (hue <= high) & (saturation >= min_saturation)
