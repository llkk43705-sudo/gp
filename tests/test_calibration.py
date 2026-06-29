from pathlib import Path

from ths_research_runner.calibration import CalibrationConfig, load_calibration, save_calibration


def test_load_missing_calibration_returns_default(tmp_path: Path):
    config = load_calibration(tmp_path / "config.json")

    assert config.search_box == [0, 0]
    assert config.screenshot_region == [0, 0, 0, 0]


def test_save_and_load_calibration(tmp_path: Path):
    path = tmp_path / "config.json"
    config = CalibrationConfig(
        search_box=[100, 200],
        screenshot_region=[10, 20, 800, 600],
        page_targets={"home": [1, 2], "finance": [3, 4]},
    )

    save_calibration(path, config)

    assert load_calibration(path) == config
