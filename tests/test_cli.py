from pathlib import Path

import ths_research_runner.cli as cli
from ths_research_runner.cli import main


def test_cli_run_with_fake_controller(tmp_path: Path):
    input_path = tmp_path / "stocks.csv"
    output_dir = tmp_path / "out"
    input_path.write_text("code,name\n600519,Moutai\n", encoding="utf-8")

    exit_code = main(["run", "--input", str(input_path), "--output", str(output_dir), "--controller", "fake"])

    assert exit_code == 0
    assert (output_dir / "summary.xlsx").exists()
    assert (output_dir / "600519_Moutai" / "01_home.png").exists()


def test_cli_run_default_mac_controller_accepts_calibration(tmp_path: Path, monkeypatch):
    input_path = tmp_path / "stocks.csv"
    output_dir = tmp_path / "out"
    input_path.write_text("code,name\n600519,Moutai\n", encoding="utf-8")
    captured = {}

    def fake_run_batch(*, stocks, output_dir, controller):
        captured["controller"] = controller
        captured["stocks"] = stocks
        captured["output_dir"] = output_dir
        return []

    monkeypatch.setattr(cli, "run_batch", fake_run_batch)

    exit_code = main(["run", "--input", str(input_path), "--output", str(output_dir)])

    assert exit_code == 0
    assert captured["stocks"][0].code == "600519"
    assert captured["output_dir"] == output_dir
    assert hasattr(captured["controller"], "calibration")


def test_cli_calibrate_writes_default_config(tmp_path: Path):
    config_path = tmp_path / "config.json"

    exit_code = main(["calibrate", "--config", str(config_path)])

    assert exit_code == 0
    assert config_path.exists()


def test_cli_run_accepts_config_path_with_fake_controller(tmp_path: Path):
    input_path = tmp_path / "stocks.csv"
    output_dir = tmp_path / "out"
    config_path = tmp_path / "config.json"
    input_path.write_text("code,name\n000001,Ping An Bank\n", encoding="utf-8")

    exit_code = main(
        [
            "run",
            "--input",
            str(input_path),
            "--output",
            str(output_dir),
            "--config",
            str(config_path),
            "--controller",
            "fake",
        ]
    )

    assert exit_code == 0
    assert (output_dir / "summary.xlsx").exists()
