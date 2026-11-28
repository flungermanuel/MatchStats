"""T5b2: `matchstats track` bestimmt die Teams (winziges Video, Fakes über team_factory)."""

import json
from dataclasses import asdict

import pytest

from conftest import requires_ffmpeg
from matchstats.cli import build_parser, main
from matchstats.domain.settings import Settings
from matchstats.domain.teams import TeamPrediction, tracks_fingerprint
from matchstats.infrastructure.config_loader import load_settings
from matchstats.infrastructure.file_library import FileLibrary
from matchstats.infrastructure.result_store import load_result
from test_track_cli import CLIP, GAME, CountingDetector, _write_video

cv2 = pytest.importorskip("cv2")

pytestmark = requires_ffmpeg


class FakeClassifier:
    """Alles team_a; merkt sich Aufrufe und welche Dateien beim Aufruf schon da waren."""

    def __init__(self) -> None:
        self.calls = 0
        self.run_dir = None
        self.files_at_call: set[str] = set()
        self.error: Exception | None = None

    def classify(self, images, boxes):
        self.calls += 1
        if self.run_dir is not None:
            self.files_at_call = {p.name for p in self.run_dir.iterdir()}
        if self.error:
            raise self.error
        return [TeamPrediction("team_a", 0.9) for _ in boxes]


class FakeGroundCheck:
    def __init__(self) -> None:
        self.share = 1.0

    def ground_shares(self, images, boxes):
        return [self.share for _ in boxes]


@pytest.fixture
def library(tmp_path):
    root = tmp_path / "lib"
    video = tmp_path / "quelle.mp4"
    _write_video(video)
    assert main(["match", "add", GAME, "--name", "Testspiel", "--library", str(root)]) == 0
    code = main(["clip", "import", str(video), "--game", GAME, "--clip", CLIP,
                 "--library", str(root)])  # fmt: skip
    assert code == 0
    return FileLibrary(root)


@pytest.fixture
def detector(monkeypatch):
    fake = CountingDetector()
    monkeypatch.setattr(
        "matchstats.infrastructure.tracking_job.build_detector", lambda variant, settings: fake
    )
    return fake


@pytest.fixture
def fakes(monkeypatch):
    """Ersetzt die Fabrik, auch falls tracking_job die Funktionen direkt importiert."""
    from matchstats.infrastructure import team_factory, tracking_job

    classifier, ground = FakeClassifier(), FakeGroundCheck()
    received: list[Settings] = []

    def build_classifier(settings):
        received.append(settings)
        return classifier, "fake-classifier"

    for name, builder in (
        ("build_team_classifier", build_classifier),
        ("build_ground_check", lambda settings: (ground, "fake-ground")),
    ):
        monkeypatch.setattr(team_factory, name, builder)
        monkeypatch.setattr(tracking_job, name, builder, raising=False)
    classifier.received = received
    return classifier, ground


def _track(library, *extra):
    return main(["track", "--game", GAME, "--clip", CLIP, "--library", str(library.root), *extra])


def _run_dir(library, run_id="run-001"):
    return library.run_dir(GAME, CLIP, run_id)


def _read(library, name, run_id="run-001"):
    return json.loads((_run_dir(library, run_id) / name).read_text(encoding="utf-8"))


def test_track_writes_teams_file_version_2_even_without_rendering(library, detector, fakes):
    assert _track(library, "--no-render") == 0

    teams = _read(library, "teams.json")
    assert teams["schema_version"] == 2
    assert [(t["label"], t["off_field"]) for t in teams["tracks"]] == [("team_a", False)]
    assert teams["stage_params"]["classifier"] == "fake-classifier"
    assert teams["stage_params"]["ground_check"] == "fake-ground"
    assert teams["versions"] == _read(library, "detections.json")["versions"]


def test_team_stage_gets_the_tracks_of_this_run(library, detector, fakes):
    _track(library, "--no-render")

    result = load_result(_run_dir(library) / "tracks.json")
    teams = _read(library, "teams.json")
    assert teams["tracks_fingerprint"] == tracks_fingerprint(result.tracks)
    assert [t["id"] for t in teams["tracks"]] == [t.id for t in result.tracks]


def test_team_stage_runs_after_tracking_and_switch_candidates_and_before_summary(
    library, detector, fakes
):
    classifier, _ground = fakes
    run = library.create_run(GAME, CLIP, asdict(load_settings()))
    classifier.run_dir = _run_dir(library, run.id)

    assert _track(library, "--run", run.id, "--no-render") == 0

    assert {"tracks.json", "id_switch_candidates.json"} <= classifier.files_at_call
    assert "summary.json" not in classifier.files_at_call


def test_team_settings_of_the_run_reach_the_factory_and_the_teams_file(
    library, detector, fakes, tmp_path
):
    classifier, _ground = fakes
    config = tmp_path / "eigene.toml"
    config.write_text("team_ground_min_share = 0.7\n", encoding="utf-8")

    assert _track(library, "--config", str(config), "--no-render") == 0

    assert classifier.received[-1].team_ground_min_share == 0.7
    assert _read(library, "teams.json")["stage_params"]["team_ground_min_share"] == 0.7


def test_summary_is_version_4_with_team_counts_and_team_runtime(library, detector, fakes):
    _track(library, "--no-render")

    summary = _read(library, "summary.json")
    assert summary["schema_version"] == 4
    assert summary["team_counts"] == {"team_a": 1, "team_b": 0, "goalkeeper": 0, "referee": 0}
    assert (summary["team_off_field_count"], summary["team_null_count"]) == (0, 0)
    assert summary["track_class_change_share"] == 0.0
    assert summary["teams_reused"] is False
    assert summary["stage_seconds"]["teams"] >= 0


def test_summary_counts_off_field_tracks_apart_from_null(library, detector, fakes):
    _classifier, ground = fakes
    ground.share = 0.0

    _track(library, "--no-render")

    summary = _read(library, "summary.json")
    assert summary["team_off_field_count"] == summary["track_count"] == 1
    assert summary["team_null_count"] == 0
    assert sum(summary["team_counts"].values()) == 0
    assert summary["track_class_change_share"] is None


def test_summary_without_tracks_has_zero_team_counts_and_no_change_share(
    library, detector, fakes, monkeypatch
):
    monkeypatch.setattr(detector, "detect", lambda image: [])

    assert _track(library) == 0

    summary = _read(library, "summary.json")
    assert summary["track_count"] == 0
    assert set(summary["team_counts"].values()) == {0}
    assert (summary["team_off_field_count"], summary["team_null_count"]) == (0, 0)
    assert summary["track_class_change_share"] is None


def test_second_call_on_the_run_reuses_the_teams_without_classifying(library, detector, fakes):
    classifier, _ground = fakes
    _track(library, "--no-render")
    first = _read(library, "teams.json")

    assert _track(library, "--run", "run-001", "--no-render") == 0

    summary = _read(library, "summary.json")
    assert classifier.calls == 1
    assert summary["teams_reused"] is True
    assert summary["stage_seconds"]["teams"] is None
    assert summary["team_counts"]["team_a"] == 1
    assert _read(library, "teams.json") == first


@pytest.mark.parametrize("calls", [1, 2], ids=["neu-berechnet", "wiederverwendet"])
def test_rendered_contact_sheet_shows_the_track_in_its_team_color(library, detector, fakes, calls):
    _track(library, *(["--no-render"] if calls == 2 else []))
    if calls == 2:
        assert _track(library, "--run", "run-001") == 0

    sheet = cv2.imread(str(_run_dir(library) / "render" / "sheet_000000.png"))

    # Linke Kante der Box (60, 20, 12, 30): blau = team_a.
    assert tuple(int(v) for v in sheet[42, 60]) == (255, 0, 0)


def test_error_in_the_team_stage_is_not_swallowed_and_no_summary_is_written(
    library, detector, fakes
):
    from matchstats.infrastructure.tracking_job import run_track_job

    classifier, _ground = fakes
    classifier.error = RuntimeError("Klassifikator kaputt")

    with pytest.raises(RuntimeError, match="Klassifikator kaputt"):
        run_track_job(library, GAME, CLIP, "whole", render=False)

    assert not (_run_dir(library) / "summary.json").exists()


def test_old_run_without_team_settings_uses_code_defaults_and_keeps_run_file(
    library, detector, fakes
):
    old = {k: v for k, v in asdict(load_settings()).items() if not k.startswith("team_")}
    run = library.create_run(GAME, CLIP, old)
    before = {p.name: p.read_bytes() for p in _run_dir(library, run.id).glob("*.json")}

    assert _track(library, "--run", run.id, "--no-render") == 0

    params = _read(library, "teams.json", run.id)["stage_params"]
    defaults = asdict(Settings())
    for name in (n for n in defaults if n.startswith("team_")):
        value = defaults[name]
        assert params[name] == (list(value) if isinstance(value, tuple) else value), name
    assert before  # run.json lag schon vor dem Lauf da
    for name, content in before.items():
        assert (_run_dir(library, run.id) / name).read_bytes() == content


def test_track_has_no_switch_to_turn_the_teams_off():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["track", "--game", "g", "--clip", "c", "--no-teams"])
