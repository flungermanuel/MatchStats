"""T6: `matchstats run <video> --out <ordner>` führt den echten Ablauf aus.

Winziges mit OpenCV erzeugtes Video (kein ffmpeg), Fake-Detektor und Fakes über team_factory.
"""

import importlib.util
import json
import sys
from dataclasses import asdict

import pytest

from matchstats.cli import main
from matchstats.domain.detection import Detection
from matchstats.domain.settings import Settings
from matchstats.domain.teams import TeamPrediction

pytest.importorskip("cv2")

from test_track_cli import _write_video  # noqa: E402

RESULT_FILES = (
    "detections.json",
    "camera.json",
    "tracks.json",
    "id_switch_candidates.json",
    "teams.json",
    "summary.json",
)
RESULT_ENTRIES = (*RESULT_FILES, "render")
INSTALL_HINT = 'pip install -e ".[track,detect]"'


class FakeDetector:
    """Zwei stillstehende Personen; die zweite fehlt beim dritten Aufruf (Lücke)."""

    def __init__(self) -> None:
        self.calls = 0
        self.variants: list[str] = []
        self.error: Exception | None = None

    def detect(self, image):
        self.calls += 1
        if self.error:
            raise self.error
        first = Detection(20.0, 20.0, 12.0, 30.0, 0.9)
        second = Detection(100.0, 30.0, 12.0, 30.0, 0.8)
        return [first] if self.calls == 3 else [first, second]


class FakeTeams:
    """Klassifikator und Rasenprüfer in einem."""

    def __init__(self) -> None:
        self.calls = 0

    def classify(self, images, boxes):
        self.calls += 1
        return [TeamPrediction("team_a", 0.9) for _ in boxes]

    def ground_shares(self, images, boxes):
        self.calls += 1
        return [1.0 for _ in boxes]


def install_fakes(monkeypatch) -> tuple[FakeDetector, FakeTeams]:
    from matchstats.infrastructure import team_factory

    detector, teams = FakeDetector(), FakeTeams()

    def build_detector(variant, settings):
        detector.variants.append(variant)
        return detector

    monkeypatch.setattr("matchstats.infrastructure.tracking_job.build_detector", build_detector)
    monkeypatch.setattr(team_factory, "build_team_classifier", lambda s: (teams, "fake"))
    monkeypatch.setattr(team_factory, "build_ground_check", lambda s: (teams, "fake-ground"))
    return detector, teams


@pytest.fixture
def fakes(monkeypatch):
    return install_fakes(monkeypatch)


@pytest.fixture
def video(tmp_path):
    path = tmp_path / "spielszene.mp4"
    _write_video(path)  # 30 Bilder, 160 x 90, 25 fps
    return path


@pytest.fixture
def out(tmp_path):
    return tmp_path / "ergebnis"


def run(video, out, *extra):
    return main(["run", str(video), "--out", str(out), *extra])


def read(out, name):
    return json.loads((out / name).read_text(encoding="utf-8"))


def config_file(tmp_path, text):
    path = tmp_path / "eigene.toml"
    path.write_text(text + "\n", encoding="utf-8")
    return path


def assert_no_results(out):
    assert not [name for name in RESULT_ENTRIES if (out / name).exists()]


# --- Ergebnisdateien --------------------------------------------------------------------


def test_run_writes_exactly_the_result_files_and_the_render_folder(video, out, fakes):
    detector, teams = fakes

    assert run(video, out) == 0

    assert sorted(p.name for p in out.iterdir()) == sorted(RESULT_ENTRIES)  # kein run.json
    assert (out / "render" / "tracks.mp4").is_file()
    assert list((out / "render").glob("sheet_*.png"))
    assert detector.calls > 0 and teams.calls > 0
    assert detector.variants == ["whole"]


def test_run_without_render_writes_teams_but_no_render_folder(video, out, fakes):
    assert run(video, out, "--no-render") == 0

    assert sorted(p.name for p in out.iterdir()) == sorted(RESULT_FILES)
    assert [t["label"] for t in read(out, "teams.json")["tracks"]] == ["team_a", "team_a"]


def test_run_summary_describes_a_fresh_run_with_teams(video, out, fakes):
    run(video, out, "--no-render")

    summary = read(out, "summary.json")
    assert summary["schema_version"] == 4
    assert summary["track_count"] == 2
    assert summary["team_counts"]["team_a"] == 2
    assert summary["detections_reused"] is False and summary["teams_reused"] is False
    assert summary["camera_compensation"] is True


def test_run_video_job_returns_the_saved_summary(video, out, fakes):
    from matchstats.infrastructure.tracking_job import run_video_job

    summary = run_video_job(video, out, render=False)

    assert summary == read(out, "summary.json")
    assert not (out / "render").exists()


def test_placeholder_pipeline_module_is_gone():
    assert importlib.util.find_spec("matchstats.application.pipeline") is None


# --- Schema der Spurdatei ---------------------------------------------------------------


def test_tracks_json_of_run_follows_schema_version_2(video, out, fakes):
    assert run(video, out, "--no-render") == 0

    data = read(out, "tracks.json")  # rohes JSON, ohne Lader

    assert set(data) == {
        "schema_version",
        "source",
        "config",
        "tracks",
        "fps",
        "frame_count",
        "versions",
    }
    assert data["schema_version"] == 2
    assert data["source"] == "spielszene.mp4"  # ohne Pfad
    assert data["fps"] == pytest.approx(25.0) and data["frame_count"] == 30
    assert set(data["config"]) == set(asdict(Settings()))  # alle Parameter des Laufs
    assert all(isinstance(k, str) and isinstance(v, str) for k, v in data["versions"].items())
    ids = [t["id"] for t in data["tracks"]]
    assert len(ids) == 2 and len(set(ids)) == len(ids)
    bridged = 0
    for track in data["tracks"]:
        assert set(track) == {"id", "points"}
        assert type(track["id"]) is int
        frames = [p["frame"] for p in track["points"]]
        assert frames == list(range(frames[0], frames[0] + len(frames)))  # ohne Lücke
        for point in track["points"]:
            assert set(point) == {
                "frame",
                "x",
                "y",
                "w",
                "h",
                "visible",
                "score",
                "uncertainty",
            }
            assert type(point["frame"]) is int
            assert all(type(point[k]) in (int, float) for k in ("x", "y", "w", "h"))
            assert type(point["visible"]) is bool
            assert point["uncertainty"] is None  # unbekannt, nicht 0
            assert (point["score"] is None) == (point["visible"] is False)
            if point["visible"]:
                assert 0 <= point["score"] <= 1
            bridged += not point["visible"]
    assert bridged > 0  # sonst wäre die Regel für überbrückte Punkte ungeprüft
    assert any(p["visible"] for t in data["tracks"] for p in t["points"])


def test_run_and_track_give_the_same_tracks_for_the_same_video(video, out, tmp_path, monkeypatch):
    from matchstats.infrastructure.file_library import FileLibrary

    root = tmp_path / "lib"
    assert main(["match", "add", "spiel-001", "--name", "Test", "--library", str(root)]) == 0
    assert main(["clip", "import", str(video), "--game", "spiel-001", "--clip", "clip1",
                 "--library", str(root)]) == 0  # fmt: skip
    install_fakes(monkeypatch)
    assert run(video, out, "--no-render") == 0
    install_fakes(monkeypatch)  # frischer Detektor, gleiche Antworten

    assert main(["track", "--game", "spiel-001", "--clip", "clip1", "--library", str(root),
                 "--no-render"]) == 0  # fmt: skip

    run_dir = FileLibrary(root).run_dir("spiel-001", "clip1", "run-001")
    tracked = read(run_dir, "tracks.json")
    direct = read(out, "tracks.json")
    assert direct["tracks"] and direct["tracks"] == tracked["tracks"]
    assert direct["config"] == tracked["config"]


# --- Konfiguration ----------------------------------------------------------------------


def test_config_file_changes_the_run_and_is_recorded_in_tracks_json(video, out, tmp_path, fakes):
    detector, _teams = fakes
    config = config_file(tmp_path, "detect_every = 3")

    assert run(video, out, "--config", str(config), "--no-render") == 0

    assert read(out, "tracks.json")["config"]["detect_every"] == 3
    assert detector.calls == 10  # 30 Bilder, jedes dritte


def test_unknown_camera_profile_keeps_compensation_on_despite_config(video, out, tmp_path, fakes):
    config = config_file(tmp_path, "camera_compensation = false")

    assert run(video, out, "--config", str(config), "--no-render") == 0

    assert (out / "camera.json").is_file()
    assert read(out, "tracks.json")["config"]["camera_compensation"] is True


# --- Ausgabeordner ----------------------------------------------------------------------


def snapshot(folder):
    return {
        str(p.relative_to(folder)): p.read_bytes() if p.is_file() else None
        for p in folder.rglob("*")
    }


@pytest.mark.parametrize("name", RESULT_ENTRIES)
@pytest.mark.parametrize("extra", [(), ("--no-render",)], ids=["mit-render", "ohne-render"])
def test_run_refuses_folder_that_already_holds_a_result(video, out, fakes, capsys, name, extra):
    detector, teams = fakes
    out.mkdir()
    if name == "render":
        (out / name).mkdir()
        (out / name / "alt.txt").write_bytes(b"alt")
    else:
        (out / name).write_bytes(b"alt")
    before = snapshot(out)

    assert run(video, out, *extra) == 2

    assert name in capsys.readouterr().err
    assert snapshot(out) == before
    assert detector.calls == 0 and teams.calls == 0


def test_second_run_into_the_same_folder_changes_nothing(video, out, fakes, capsys):
    detector, _teams = fakes
    assert run(video, out) == 0
    before, calls = snapshot(out), detector.calls
    capsys.readouterr()

    assert run(video, out) == 2

    assert "tracks.json" in capsys.readouterr().err
    assert snapshot(out) == before and detector.calls == calls


def test_run_allows_an_existing_folder_with_foreign_files(video, out, fakes):
    out.mkdir()
    (out / "notizen.txt").write_bytes(b"meins")

    assert run(video, out, "--no-render") == 0

    assert (out / "notizen.txt").read_bytes() == b"meins"
    assert (out / "tracks.json").is_file()


def test_run_fails_when_out_is_a_file(video, out, fakes, capsys):
    detector, _teams = fakes
    out.write_bytes(b"datei")

    assert run(video, out) == 2

    assert capsys.readouterr().err.strip()
    assert out.read_bytes() == b"datei" and detector.calls == 0


def test_run_fails_before_detection_when_out_cannot_be_created(video, tmp_path, fakes, capsys):
    detector, _teams = fakes
    parent = tmp_path / "datei.txt"
    parent.write_bytes(b"datei")

    assert run(video, parent / "ergebnis") == 2

    assert capsys.readouterr().err.strip()
    assert parent.read_bytes() == b"datei" and detector.calls == 0


# --- Frühe Fehler -----------------------------------------------------------------------


def test_run_with_unreadable_video_fails_without_result_files(tmp_path, out, fakes, capsys):
    detector, _teams = fakes
    broken = tmp_path / "kaputt.mp4"
    broken.write_bytes(b"dummy")

    assert run(broken, out) == 2

    assert "kaputt.mp4" in capsys.readouterr().err
    assert detector.calls == 0
    assert_no_results(out)


@pytest.mark.parametrize(
    "line, word", [("gibt_es_nicht = 1", "gibt_es_nicht"), ("detect_every = 0", "detect_every")]
)
def test_run_with_invalid_config_fails_without_result_files(
    video, out, tmp_path, fakes, capsys, line, word
):
    detector, _teams = fakes

    assert run(video, out, "--config", str(config_file(tmp_path, line))) == 2

    assert word in capsys.readouterr().err
    assert detector.calls == 0
    assert_no_results(out)


def test_run_with_missing_config_file_fails_without_result_files(
    video, out, tmp_path, fakes, capsys
):
    assert run(video, out, "--config", str(tmp_path / "fehlt.toml")) == 2

    assert "fehlt.toml" in capsys.readouterr().err
    assert_no_results(out)


@pytest.mark.parametrize("error", [ValueError("Wert kaputt"), OSError("Modell nicht ladbar")])
def test_run_reports_value_and_os_errors_with_exit_code_2(video, out, fakes, capsys, error):
    detector, _teams = fakes
    detector.error = error

    assert run(video, out) == 2

    assert str(error) in capsys.readouterr().err


# --- Fehlendes Extra --------------------------------------------------------------------


def test_run_without_detector_library_names_the_install_command(video, out, fakes, capsys):
    detector, _teams = fakes
    detector.error = ModuleNotFoundError("No module named 'rfdetr'", name="rfdetr")

    assert run(video, out) == 2

    error = capsys.readouterr().err
    assert "rfdetr" in error and INSTALL_HINT in error


def test_run_without_tracking_libraries_names_the_install_command(video, out, monkeypatch, capsys):
    import matchstats.infrastructure

    monkeypatch.delattr(matchstats.infrastructure, "tracking_job", raising=False)
    monkeypatch.setitem(sys.modules, "matchstats.infrastructure.tracking_job", None)

    assert run(video, out) == 2

    assert INSTALL_HINT in capsys.readouterr().err
    assert_no_results(out)
