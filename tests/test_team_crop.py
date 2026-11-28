"""T5b1 Pflichttest: Farbmerkmal auf Ganzbild und auf crop_box-Ausschnitt ist gleich.

Vertrag: crop_box(image, box, settings) -> (Ausschnitt, verschobene Box). Der Ausschnitt
enthält die GANZE Box und den Fußstreifen (T5c2a), auf die Bildgrenzen gekürzt; sein
Ursprung ist ganzzahlig und gerade.

Synthetisches Bild: Rasen, zwei Trikotfarben, Boxen teils am oder über dem Bildrand, teils mit
.5-Koordinaten (die Rundung darf durch das Verschieben der Box nicht kippen).
"""

import numpy as np
import pytest

from matchstats.application.team_stage import crop_box
from matchstats.domain.detection import Detection
from matchstats.domain.settings import Settings
from matchstats.infrastructure.color_team_classifier import ColorTeamClassifier

GRASS = (60, 160, 60)
RED = (200, 30, 30)
BLUE = (30, 40, 200)
SHORTS = (20, 20, 20)
WIDTH, HEIGHT = 320, 260


def paint_player(image, box, color, seed):
    """Oberkörper in Trikotfarbe, unten dunkel; was außerhalb des Bildes liegt, entfällt."""
    rng = np.random.default_rng(seed)
    x0, y0 = round(box.x), round(box.y)
    w, h = round(box.w), round(box.h)
    patch = np.empty((h, w, 3), np.uint8)
    patch[: h // 2] = color
    patch[h // 2 :] = SHORTS
    patch = np.clip(patch.astype(int) + rng.integers(-3, 4, patch.shape), 0, 255).astype(np.uint8)
    ys, xs = slice(max(0, y0), min(HEIGHT, y0 + h)), slice(max(0, x0), min(WIDTH, x0 + w))
    image[ys, xs] = patch[ys.start - y0 : ys.stop - y0, xs.start - x0 : xs.stop - x0]


def scene():
    image = np.empty((HEIGHT, WIDTH, 3), np.uint8)
    image[:] = GRASS
    boxes = [
        Detection(10.0, 10.0, 40.0, 100.0, 1.0),  # innen
        Detection(70.5, 12.5, 40.0, 100.0, 1.0),  # .5-Koordinaten
        Detection(131.5, 11.0, 40.0, 100.0, 1.0),  # .5 nur in x
        Detection(-12.0, 130.0, 40.0, 100.0, 1.0),  # ragt links heraus
        Detection(60.0, -30.0, 40.0, 100.0, 1.0),  # ragt oben heraus
        Detection(290.5, 140.0, 40.0, 100.0, 1.0),  # ragt rechts heraus, .5
        Detection(200.0, 200.5, 40.0, 100.0, 1.0),  # ragt unten heraus
        Detection(150.0, 130.5, 40.0, 100.0, 1.0),  # innen
        Detection(231.0, 15.0, 40.0, 100.0, 1.0),  # ungerade Koordinate
        Detection(105.5, 135.5, 40.0, 100.0, 1.0),  # .5 in x und y
    ]
    for i, box in enumerate(boxes):
        paint_player(image, box, RED if i % 2 == 0 else BLUE, seed=i)
    return image, boxes


def test_classify_on_crops_equals_classify_on_whole_image():
    image, boxes = scene()
    classifier = ColorTeamClassifier(Settings())

    whole = classifier.classify([image] * len(boxes), boxes)
    crops = [crop_box(image, box, Settings()) for box in boxes]
    cropped = classifier.classify([c[0] for c in crops], [c[1] for c in crops])

    assert cropped == whole
    assert {"team_a", "team_b"} <= {p.label for p in whole}  # nicht trivial (nicht alles unbekannt)


def test_crop_origin_is_even_integer_and_crop_fits_into_the_image():
    image, boxes = scene()

    for box in boxes:
        crop, shifted = crop_box(image, box, Settings())
        ox, oy = box.x - shifted.x, box.y - shifted.y
        assert ox == int(ox) and oy == int(oy)
        assert int(ox) % 2 == 0 and int(oy) % 2 == 0
        assert crop.shape[0] <= image.shape[0] and crop.shape[1] <= image.shape[1]
        assert crop.shape[2] == 3


def test_crop_is_the_image_region_around_the_whole_box_and_keeps_box_size():
    image, _ = scene()
    box = Detection(100.0, 50.0, 40.0, 100.0, 0.7)

    crop, shifted = crop_box(image, box, Settings())

    assert (shifted.w, shifted.h, shifted.score) == (box.w, box.h, box.score)
    assert shifted.x >= 0 and shifted.y >= 0
    assert shifted.x + shifted.w <= crop.shape[1]
    assert shifted.y + shifted.h <= crop.shape[0]
    x0, y0 = round(box.x - shifted.x), round(box.y - shifted.y)
    assert np.array_equal(crop, image[y0 : y0 + crop.shape[0], x0 : x0 + crop.shape[1]])


def test_crop_of_box_sticking_out_of_the_image_is_clipped_to_the_image():
    image, _ = scene()
    box = Detection(-12.0, -30.0, 40.0, 100.0, 1.0)

    crop, _shifted = crop_box(image, box, Settings())

    assert crop.shape[0] >= 70 and crop.shape[1] >= 28  # sichtbarer Teil der Box ist enthalten
    assert crop.shape[0] <= image.shape[0] and crop.shape[1] <= image.shape[1]


def test_crop_is_a_copy_and_does_not_keep_the_whole_frame_alive():
    image = np.zeros((120, 160, 3), dtype=np.uint8)
    crop, _ = crop_box(image, Detection(x=40, y=30, w=20, h=50, score=0.9), Settings())
    assert crop.flags.owndata
    assert not np.shares_memory(crop, image)


# --- T5c2a: Ausschnitt enthält auch den Fußstreifen -------------------------------------


def test_crop_covers_box_and_ground_strip_with_one_pixel_margin_and_even_origin():
    image = np.zeros((HEIGHT, WIDTH, 3), np.uint8)
    # Box 100..140 x 50..150, Fußstreifen 80..160 x 140..165.
    crop, shifted = crop_box(image, Detection(100.0, 50.0, 40.0, 100.0, 0.7), Settings())

    assert (100.0 - shifted.x, 50.0 - shifted.y) == (78, 48)  # 79 und 49 auf gerade abgerundet
    assert crop.shape == (166 - 48, 161 - 78, 3)


def test_crop_follows_the_ground_strip_settings():
    image = np.zeros((HEIGHT, WIDTH, 3), np.uint8)
    settings = Settings(team_ground_strip_side=1.0, team_ground_strip_bottom=1.5)

    crop, shifted = crop_box(image, Detection(100.0, 50.0, 40.0, 100.0, 1.0), settings)

    assert (100.0 - shifted.x, 50.0 - shifted.y) == (58, 48)
    assert crop.shape == (201 - 48, 181 - 58, 3)


@pytest.mark.parametrize(
    "x, y",
    [(-300, 50), (700, 50), (100, -400), (100, 700), (-300, -400), (700, 700)],
    ids=["links", "rechts", "oben", "unten", "oben-links", "unten-rechts"],
)
def test_crop_of_box_entirely_outside_the_image_is_empty_and_gives_unknown(x, y):
    image = np.full((HEIGHT, WIDTH, 3), RED, np.uint8)
    box = Detection(float(x), float(y), 40.0, 100.0, 1.0)

    crop, shifted = crop_box(image, box, Settings())

    assert crop.size == 0
    assert ColorTeamClassifier(Settings()).classify([crop], [shifted])[0].label is None
    assert ColorTeamClassifier(Settings()).classify([image], [box])[0].label is None


NOISY_W, NOISY_H = 320, 240


def noisy_image(seed=11):
    """Pixelrauschen: links etwa zur Hälfte Rasen (auch verwaschen), rechts gar kein Grün.

    Rechts greift darum immer der Rückfall auf die HSV-Maske, links die Rasenfarbe aus dem
    Fußstreifen. Weil jedes Pixel anders ist, verschiebt schon eine falsche Zeile das Merkmal.
    """
    rng = np.random.default_rng(seed)
    palette = np.array([RED, BLUE, (130, 165, 125), (145, 168, 142), (60, 160, 60)])
    half = (NOISY_H, NOISY_W // 2)
    left = palette[rng.choice(5, half, p=[0.2, 0.2, 0.3, 0.15, 0.15])]
    no_green = np.array([RED, BLUE, (128, 128, 128)])
    right = no_green[rng.integers(0, 3, half)]
    # Oben rechts mehr Rot, ganz links mehr Blau: Boxen bekommen verschiedene Farbanteile.
    right[: NOISY_H // 2][rng.random((NOISY_H // 2, NOISY_W // 2)) < 0.5] = RED
    left[:, : NOISY_W // 4][rng.random((NOISY_H, NOISY_W // 4)) < 0.4] = BLUE
    image = np.concatenate([left, right], axis=1).astype(int)
    image += rng.integers(-12, 13, image.shape)
    return np.clip(image, 0, 255).astype(np.uint8)


def random_boxes(count=240, seed=5):
    """Abwechselnd ganzzahlige, einstellige und .5-Koordinaten, auch über alle Ränder hinaus."""
    rng = np.random.default_rng(seed)
    boxes = []
    for i in range(count):
        values = [
            float(rng.uniform(-30, NOISY_W - 5)),
            float(rng.uniform(-40, NOISY_H - 20)),
            float(rng.uniform(12, 60)),
            float(rng.uniform(30, 110)),
        ]
        if i % 3 == 0:
            values = [float(round(v)) for v in values]
        elif i % 3 == 1:
            values = [round(v, 1) for v in values]
        else:
            values = [float(np.floor(v)) + 0.5 for v in values]
        boxes.append(Detection(*values, 1.0))
    return boxes


EDGE_BOXES = [
    Detection(-12.5, 60.0, 40.0, 100.0, 1.0),  # linker Rand
    Detection(299.5, 60.0, 40.0, 100.0, 1.0),  # rechter Rand
    Detection(60.0, -30.5, 40.0, 100.0, 1.0),  # oberer Rand
    Detection(60.0, 180.5, 40.0, 100.0, 1.0),  # unterer Rand
    Detection(60.0, 138.0, 40.0, 100.0, 1.0),  # Box im Bild, Streifen unten abgeschnitten
    Detection(60.0, 150.0, 40.0, 100.0, 1.0),  # Streifen ganz unter dem Bild
    Detection(-30.3, 20.0, 40.0, 100.0, 1.0),  # Streifen seitlich links über das Bild hinaus
    Detection(310.7, 20.0, 40.0, 100.0, 1.0),  # Streifen seitlich rechts über das Bild hinaus
    Detection(-200.0, 20.0, 40.0, 100.0, 1.0),  # ganz links außerhalb
    Detection(400.5, 20.0, 40.0, 100.0, 1.0),  # ganz rechts außerhalb
    Detection(60.0, -200.0, 40.0, 100.0, 1.0),  # ganz oberhalb
    Detection(60.0, 300.5, 40.0, 100.0, 1.0),  # ganz unterhalb
    Detection(-45.0, 20.0, 40.0, 100.0, 1.0),  # Box draußen, nur der Streifen ragt ins Bild
]

STRIP_VARIANTS = {
    "standard": {},
    "ohne-lab-rasen": {"team_grass_lab_distance": 0.0},
    "grosser-streifen": {
        "team_ground_strip_side": 1.3,
        "team_ground_strip_top": 0.4,
        "team_ground_strip_bottom": 1.6,
    },
    "streifen-oben": {
        "team_ground_strip_side": 0.0,
        "team_ground_strip_top": 0.0,
        "team_ground_strip_bottom": 0.15,
    },
    "krumme-werte": {
        "team_torso_top": 0.0,
        "team_torso_width": 1.0,
        "team_ground_strip_side": 0.33,
        "team_ground_strip_top": 0.77,
        "team_ground_strip_bottom": 1.03,
    },
}


@pytest.mark.parametrize("overrides", STRIP_VARIANTS.values(), ids=STRIP_VARIANTS.keys())
def test_crop_and_whole_image_give_identical_predictions_for_many_boxes(overrides):
    image = noisy_image()
    boxes = EDGE_BOXES + random_boxes()
    settings = Settings(**overrides)
    classifier = ColorTeamClassifier(settings)

    crops = [crop_box(image, box, settings) for box in boxes]
    cropped = classifier.classify([c[0] for c in crops], [c[1] for c in crops])
    whole = classifier.classify([image] * len(boxes), boxes)

    assert cropped == whole  # volle Vorhersage inklusive Konfidenz
    # Nicht trivial: beide Teams, Unbekannte und viele verschiedene Konfidenzen.
    assert {"team_a", "team_b", None} <= {p.label for p in whole}
    assert len({p.confidence for p in whole}) > 50
