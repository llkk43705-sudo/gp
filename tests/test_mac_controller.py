from pathlib import Path

import pytest

from ths_research_runner.calibration import CalibrationConfig
from ths_research_runner.controller import MacTonghuashunController
from ths_research_runner.models import ResearchPage, StockRecord


class RecordingCommandRunner:
    def __init__(self):
        self.commands: list[list[str]] = []

    def run(self, command: list[str]) -> None:
        self.commands.append(command)


def test_mac_controller_reports_missing_app(tmp_path: Path):
    controller = MacTonghuashunController(
        app_path=str(tmp_path / "Missing.app"),
        command_runner=RecordingCommandRunner(),
    )

    with pytest.raises(FileNotFoundError, match="Tonghuashun app not found"):
        controller.launch_or_focus()


def test_mac_controller_launches_existing_app(tmp_path: Path):
    app = tmp_path / "同花顺.app"
    app.mkdir()
    runner = RecordingCommandRunner()
    controller = MacTonghuashunController(app_path=str(app), command_runner=runner)

    controller.launch_or_focus()

    assert runner.commands == [["open", "-a", str(app)]]


def test_mac_controller_opens_stock_with_calibrated_search_box(tmp_path: Path):
    app = tmp_path / "同花顺.app"
    app.mkdir()
    runner = RecordingCommandRunner()
    controller = MacTonghuashunController(
        app_path=str(app),
        calibration=CalibrationConfig(search_box=[100, 200]),
        command_runner=runner,
    )

    controller.open_stock(StockRecord(code="600519"))

    joined = "\n".join(" ".join(command) for command in runner.commands)
    assert "osascript" in joined
    assert "click at {100, 200}" in joined
    assert 'keystroke "600519"' in joined
    assert "key code 36" in joined


def test_mac_controller_captures_page_with_calibrated_target(tmp_path: Path):
    app = tmp_path / "同花顺.app"
    app.mkdir()
    runner = RecordingCommandRunner()
    output = tmp_path / "shot.png"
    controller = MacTonghuashunController(
        app_path=str(app),
        calibration=CalibrationConfig(
            screenshot_region=[10, 20, 800, 600],
            page_targets={"home": [300, 400]},
        ),
        command_runner=runner,
    )

    controller.capture_page(ResearchPage.HOME, output)

    assert runner.commands[0][0] == "osascript"
    assert "click at {300, 400}" in runner.commands[0][-1]
    assert runner.commands[1] == ["screencapture", "-R", "10,20,800,600", str(output)]


def test_mac_controller_rejects_unknown_page_target():
    controller = MacTonghuashunController(
        app_path="/Applications/同花顺.app",
        calibration=CalibrationConfig(page_targets={}),
        command_runner=RecordingCommandRunner(),
    )

    with pytest.raises(RuntimeError, match="missing calibrated page target"):
        controller.page_target(ResearchPage.HOME)
