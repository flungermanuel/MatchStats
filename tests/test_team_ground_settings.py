"""T5c2b: Parameter des Rasen-Filters und Ablehnung von nan/inf bei den Teamparametern."""

import math
import tomllib
from pathlib import Path

import pytest

from matchstats.domain.settings import Settings
from matchstats.infrastructure.config_loader import load_settings

DEFAULT_TOML = Path(__file__).resolve().parents[1] / "src/matchstats/infrastructure/default.toml"
GROUND_DEFAULTS = {"team_ground_min_share": 0.5, "team_ground_min_rows": 3}
FLOAT_TEAM_FIELDS = (
    "team_upper_body_fraction",
    "team_outlier_max_share",
    "team_min_cluster_distance",
    "team_torso_top",
    "team_torso_width",
    "team_ground_strip_side",
    "team_ground_strip_top",
    "team_ground_strip_bottom",
    "team_grass_lab_distance",
    "team_vote_min_box_height",
    "team_ground_min_share",
)
NOT_FINITE = (math.nan, math.inf, -math.inf)


@pytest.mark.parametrize("name, value", GROUND_DEFAULTS.items())
def test_ground_filter_setting_has_the_specified_default_in_code_and_file(name, value):
    assert getattr(Settings(), name) == value
    assert tomllib.loads(DEFAULT_TOML.read_text(encoding="utf-8"))[name] == value
    assert getattr(load_settings(), name) == value


@pytest.mark.parametrize(
    "name, value",
    [
        ("team_ground_min_share", 0.0),
        ("team_ground_min_share", 1.0),
        ("team_ground_min_rows", 1),
    ],
)
def test_ground_filter_boundary_values_are_accepted(name, value):
    assert getattr(Settings(**{name: value}), name) == value


@pytest.mark.parametrize(
    "name, value",
    [
        ("team_ground_min_share", -0.01),
        ("team_ground_min_share", 1.01),
        ("team_ground_min_rows", 0),
        ("team_ground_min_rows", -1),
    ],
)
def test_invalid_ground_filter_setting_is_rejected_with_its_name(name, value):
    with pytest.raises(ValueError, match=name):
        Settings(**{name: value})


def test_list_of_float_team_settings_is_complete():
    defaults = vars(Settings())

    floats = {n for n, v in defaults.items() if n.startswith("team_") and isinstance(v, float)}

    assert floats == set(FLOAT_TEAM_FIELDS)


@pytest.mark.parametrize("value", NOT_FINITE, ids=["nan", "inf", "minus-inf"])
@pytest.mark.parametrize("name", FLOAT_TEAM_FIELDS)
def test_non_finite_team_setting_is_rejected_with_its_name(name, value):
    with pytest.raises(ValueError, match=name):
        Settings(**{name: value})


@pytest.mark.parametrize("text", ["nan", "inf", "-inf"])
@pytest.mark.parametrize("name", FLOAT_TEAM_FIELDS)
def test_non_finite_team_setting_in_a_config_file_is_rejected_with_its_name(tmp_path, name, text):
    config = tmp_path / "mein.toml"
    config.write_text(f"{name} = {text}\n", encoding="utf-8")

    with pytest.raises(ValueError, match=name):
        load_settings(config)


@pytest.mark.parametrize("value", NOT_FINITE, ids=["nan", "inf", "minus-inf"])
@pytest.mark.parametrize("position", [0, 1])
def test_non_finite_value_in_the_grass_hue_range_is_rejected(position, value):
    hue_range = [35.0, 85.0]
    hue_range[position] = value

    with pytest.raises(ValueError, match="team_grass_hue_range"):
        Settings(team_grass_hue_range=tuple(hue_range))
