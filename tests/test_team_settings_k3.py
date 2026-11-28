"""T5c2a: neue Parameter (Prüfung, default.toml) und Cache-Schlüssel."""

import tomllib
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pytest

from matchstats.application.team_stage import team_params, team_stage
from matchstats.domain.result import RunResult
from matchstats.domain.settings import Settings
from matchstats.domain.teams import TeamPrediction
from matchstats.domain.tracking import Track, TrackPoint
from matchstats.infrastructure.config_loader import load_settings
from matchstats.infrastructure.stage_files import FileStageStore

DEFAULT_TOML = Path(__file__).resolve().parents[1] / "src/matchstats/infrastructure/default.toml"

NEW_DEFAULTS = {
    "team_torso_top": 0.18,
    "team_torso_width": 0.6,
    "team_ground_strip_side": 0.5,
    "team_ground_strip_top": 0.9,
    "team_ground_strip_bottom": 1.15,
    "team_grass_lab_distance": 0.12,
}
K3_DEFAULTS = {**NEW_DEFAULTS, "team_min_cluster_distance": 0.15}


@pytest.mark.parametrize("name, value", K3_DEFAULTS.items())
def test_k3_setting_has_the_specified_default(name, value):
    assert getattr(Settings(), name) == value


@pytest.mark.parametrize("name, value", K3_DEFAULTS.items())
def test_default_toml_lists_the_k3_setting_with_the_specified_value(name, value):
    assert tomllib.loads(DEFAULT_TOML.read_text(encoding="utf-8"))[name] == value
    assert getattr(load_settings(), name) == value


def test_cluster_count_and_upper_body_fraction_stay_unchanged():
    settings = load_settings()

    assert (settings.team_cluster_count, settings.team_upper_body_fraction) == (4, 0.5)


@pytest.mark.parametrize(
    "values",
    [
        {"team_torso_top": 0.0},
        {"team_torso_top": 0.49},
        {"team_torso_top": 0.3, "team_upper_body_fraction": 0.31},
        {"team_torso_width": 0.01},
        {"team_torso_width": 1.0},
        {"team_ground_strip_side": 0.0},
        {"team_ground_strip_top": 0.0},
        {"team_ground_strip_top": 0.9, "team_ground_strip_bottom": 0.91},
        {"team_grass_lab_distance": 0.0},
    ],
)
def test_k3_boundary_values_are_accepted(values):
    settings = Settings(**values)

    assert all(getattr(settings, name) == value for name, value in values.items())


@pytest.mark.parametrize(
    "values, name",
    [
        ({"team_torso_top": -0.01}, "team_torso_top"),
        ({"team_torso_top": 0.5}, "team_torso_top"),
        ({"team_torso_top": 0.6}, "team_torso_top"),
        ({"team_upper_body_fraction": 0.18}, "team_torso_top"),
        ({"team_torso_width": 0.0}, "team_torso_width"),
        ({"team_torso_width": -0.1}, "team_torso_width"),
        ({"team_torso_width": 1.01}, "team_torso_width"),
        ({"team_ground_strip_side": -0.01}, "team_ground_strip_side"),
        ({"team_ground_strip_top": -0.01}, "team_ground_strip_top"),
        ({"team_ground_strip_top": 1.15}, "team_ground_strip_top"),
        ({"team_ground_strip_top": 1.2}, "team_ground_strip_top"),
        ({"team_ground_strip_bottom": 0.9}, "team_ground_strip_bottom"),
        ({"team_grass_lab_distance": -0.01}, "team_grass_lab_distance"),
    ],
)
def test_invalid_k3_setting_is_rejected_with_its_name(values, name):
    with pytest.raises(ValueError, match=name):
        Settings(**values)


@pytest.mark.parametrize(
    "line, name",
    [
        ("team_torso_top = 0.5", "team_torso_top"),
        ("team_torso_width = 0.0", "team_torso_width"),
        ("team_ground_strip_side = -1.0", "team_ground_strip_side"),
        ("team_ground_strip_bottom = 0.5", "team_ground_strip_bottom"),
        ("team_grass_lab_distance = -0.1", "team_grass_lab_distance"),
    ],
)
def test_invalid_k3_setting_in_a_config_file_names_the_parameter(tmp_path, line, name):
    config = tmp_path / "mein.toml"
    config.write_text(line + "\n", encoding="utf-8")

    with pytest.raises(ValueError, match=name):
        load_settings(config)


@pytest.mark.parametrize("name, value", K3_DEFAULTS.items())
def test_every_k3_setting_is_part_of_the_cache_key(name, value):
    changed = replace(Settings(), **{name: value + 0.01})

    default_params = team_params(Settings(), "color-lab", "grass-hsv")

    assert default_params[name] == value
    assert team_params(changed, "color-lab", "grass-hsv") != default_params


class Source:
    name = "clip.mp4"
    fps = 25.0
    frame_count = 20
    frame_size = (64, 36)

    def __init__(self) -> None:
        self.reads = 0

    def frames(self, every: int):
        self.reads += 1
        for index in range(0, self.frame_count, every):
            yield index, np.zeros((36, 64, 3), np.uint8)


class GroundCheck:
    def ground_shares(self, images, boxes):
        return [1.0 for _ in boxes]


class Classifier:
    def classify(self, images, boxes):
        return [TeamPrediction("team_a", 0.9) for _ in boxes]


def test_saved_teams_file_with_parameters_from_before_k3_is_recomputed(tmp_path):
    points = tuple(TrackPoint(f, 5.0, 4.0, 20.0, 30.0, True, 0.9) for f in (0, 5, 10))
    result = RunResult(
        source="clip.mp4",
        settings=asdict(Settings()),
        tracks=(Track(1, points),),
        fps=25.0,
        frame_count=20,
    )
    store = FileStageStore(tmp_path)

    def run(source):
        return team_stage(
            result,
            source,
            Classifier(),
            "color-lab",
            GroundCheck(),
            "grass-hsv",
            Settings(),
            store,
            {},
        )

    current, _ = run(Source())
    old_params = {k: v for k, v in current.stage_params.items() if k not in NEW_DEFAULTS}
    old_params |= {"classifier": "color", "team_min_cluster_distance": 0.2}
    store.save_teams(replace(current, stage_params=old_params))

    source = Source()
    doc, reused = run(source)

    assert reused is False and source.reads == 1
    assert doc.stage_params["classifier"] == "color-lab"
    assert set(NEW_DEFAULTS) <= set(store.load_teams().stage_params)


def test_team_stage_cuts_the_crop_with_the_ground_strip_of_the_given_settings(tmp_path):
    # Box x 40..48, Streifen seitlich 2 Boxbreiten: x ab 24, minus 1, gerade -> Ursprung 22.
    points = (TrackPoint(0, 40.0, 4.0, 8.0, 20.0, True, 0.9),)
    settings = Settings(team_ground_strip_side=2.0)
    result = RunResult(
        source="clip.mp4",
        settings=asdict(settings),
        tracks=(Track(1, points),),
        fps=25.0,
        frame_count=20,
    )
    seen = []

    class Recorder(Classifier):
        def classify(self, images, boxes):
            seen.extend(boxes)
            return super().classify(images, boxes)

    team_stage(
        result,
        Source(),
        Recorder(),
        "color-lab",
        GroundCheck(),
        "grass-hsv",
        settings,
        FileStageStore(tmp_path),
        {},
    )

    assert [box.x for box in seen] == [18.0]
