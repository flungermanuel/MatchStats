"""Kommandozeile: `matchstats run` (T6) und `sample-frames`, `evaluate`."""

import json
import subprocess
import sys

import pytest

from conftest import requires_ffmpeg
from matchstats.cli import main


def test_run_creates_a_valid_result(tmp_path, monkeypatch):
    pytest.importorskip("cv2")
    from test_run_cli import install_fakes
    from test_track_cli import _write_video

    install_fakes(monkeypatch)
    clip = tmp_path / "clip.mp4"
    _write_video(clip)
    out = tmp_path / "ergebnis"

    code = main(["run", str(clip), "--out", str(out)])

    assert code == 0
    result = json.loads((out / "tracks.json").read_text(encoding="utf-8"))
    assert result["schema_version"] == 2
    assert result["source"] == "clip.mp4"  # nur der Dateiname, kein Pfad
    assert result["tracks"] != []
    assert result["config"]["detect_every"] == 5


def test_run_fails_for_missing_clip(tmp_path):
    code = main(["run", str(tmp_path / "gibt_es_nicht.mp4"), "--out", str(tmp_path / "out")])

    assert code != 0
    assert not (tmp_path / "out" / "tracks.json").exists()


@requires_ffmpeg
def test_sample_frames_command_writes_frames_and_manifest(make_clip, tmp_path, capsys):
    out = tmp_path / "frames"
    code = main(["sample-frames", str(make_clip("clip1.mp4")), "--out", str(out), "--count", "3"])

    assert code == 0
    assert len(list(out.glob("clip1_f*.png"))) == 3
    assert len(json.loads((out / "manifest.json").read_text(encoding="utf-8"))) == 3
    assert capsys.readouterr().out.strip() != ""


@requires_ffmpeg
def test_sample_frames_command_uses_frames_per_clip_from_settings_by_default(make_clip, tmp_path):
    out = tmp_path / "frames"
    code = main(["sample-frames", str(make_clip("clip1.mp4")), "--out", str(out)])

    assert code == 0
    assert len(list(out.glob("clip1_f*.png"))) == 20


@requires_ffmpeg
def test_sample_frames_command_accepts_several_clips(make_clip, tmp_path):
    out = tmp_path / "frames"
    clips = [str(make_clip("clip1.mp4")), str(make_clip("clip2.mp4"))]
    code = main(["sample-frames", *clips, "--out", str(out), "--count", "2"])

    assert code == 0
    assert len(list(out.glob("clip1_f*.png"))) == 2
    assert len(list(out.glob("clip2_f*.png"))) == 2


def test_sample_frames_command_fails_with_exit_2_for_missing_clip(tmp_path, capsys):
    code = main(
        ["sample-frames", str(tmp_path / "gibt_es_nicht.mp4"), "--out", str(tmp_path / "f")]
    )

    assert code == 2
    assert capsys.readouterr().err.strip() != ""


def test_module_entry_point_reports_a_missing_clip_with_exit_code_2(tmp_path):
    missing = tmp_path / "gibt_es_nicht.mp4"
    proc = subprocess.run(
        [sys.executable, "-m", "matchstats", "run", str(missing), "--out", str(tmp_path / "o")],
        capture_output=True,
        text=True,
    )

    assert proc.returncode == 2, proc.stderr
    assert "gibt_es_nicht.mp4" in proc.stderr


def test_evaluate_reports_missing_testset_with_exit_code_2(tmp_path):
    code = main(
        ["evaluate", "--testset", str(tmp_path / "fehlt.json"), "--out", str(tmp_path / "out")]
    )

    assert code == 2
