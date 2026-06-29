from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Protocol

from PIL import Image

from ths_research_runner.calibration import CalibrationConfig
from ths_research_runner.models import ResearchPage, StockRecord
from ths_research_runner.safety import assert_safe_ui_target


class TonghuashunController(Protocol):
    def launch_or_focus(self) -> None:
        ...

    def open_stock(self, stock: StockRecord) -> None:
        ...

    def capture_page(self, page: ResearchPage, output_path: Path) -> None:
        ...


class FakeTonghuashunController:
    def __init__(self, fail_pages: dict[ResearchPage, str] | None = None):
        self.fail_pages = fail_pages or {}
        self.current_stock: StockRecord | None = None

    def launch_or_focus(self) -> None:
        return None

    def open_stock(self, stock: StockRecord) -> None:
        self.current_stock = stock

    def capture_page(self, page: ResearchPage, output_path: Path) -> None:
        if page in self.fail_pages:
            raise RuntimeError(self.fail_pages[page])
        output_path.parent.mkdir(parents=True, exist_ok=True)
        image = Image.new("RGB", (320, 180), color=(245, 245, 245))
        image.save(output_path)


class CommandRunner:
    def run(self, command: list[str]) -> None:
        subprocess.run(command, check=True)


class MacTonghuashunController:
    def __init__(
        self,
        app_path: str = "/Applications/同花顺.app",
        calibration: CalibrationConfig | None = None,
        command_runner: CommandRunner | None = None,
    ):
        self.app_path = Path(app_path)
        self.calibration = calibration or CalibrationConfig()
        self.command_runner = command_runner or CommandRunner()

    def assert_safe_target(self, label: str) -> None:
        assert_safe_ui_target(label)

    def page_target(self, page: ResearchPage) -> list[int]:
        label = page.value
        self.assert_safe_target(label)
        if label not in self.calibration.page_targets:
            raise RuntimeError(f"missing calibrated page target: {label}")
        return self.calibration.page_targets[label]

    def screencapture_command(self, output_path: Path) -> list[str]:
        region = self.calibration.screenshot_region
        if not _is_valid_screenshot_region(region):
            raise RuntimeError("invalid screenshot region")
        x, y, width, height = region
        return ["screencapture", "-R", f"{x},{y},{width},{height}", str(output_path)]

    def launch_or_focus(self) -> None:
        if not self.app_path.exists():
            raise FileNotFoundError(f"Tonghuashun app not found at {self.app_path}")
        self.command_runner.run(["open", "-a", str(self.app_path)])

    def open_stock(self, stock: StockRecord) -> None:
        self._click(self.calibration.search_box, label="search_box")
        self._run_osascript(
            f'''
            tell application "System Events"
              keystroke "a" using command down
              keystroke "{_escape_applescript(stock.code)}"
              key code 36
            end tell
            '''
        )

    def capture_page(self, page: ResearchPage, output_path: Path) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        capture_command = self.screencapture_command(output_path)
        self._click(self.page_target(page), label=page.value)
        self.command_runner.run(capture_command)

    def _click(self, point: list[int], label: str) -> None:
        self.assert_safe_target(label)
        if not _is_int_list(point, length=2):
            raise RuntimeError(f"invalid calibrated point: {label}")
        if point == [0, 0]:
            raise RuntimeError(f"missing calibrated point: {label}")
        x, y = point
        self._run_osascript(
            f'''
            tell application "System Events"
              click at {{{x}, {y}}}
            end tell
            '''
        )

    def _run_osascript(self, script: str) -> None:
        self.command_runner.run(["osascript", "-e", script.strip()])


def _escape_applescript(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def _is_int_list(values: list[object], length: int) -> bool:
    return len(values) == length and all(type(value) is int for value in values)


def _is_valid_screenshot_region(values: list[object]) -> bool:
    if not _is_int_list(values, length=4):
        return False
    x, y, width, height = values
    return x >= 0 and y >= 0 and width > 0 and height > 0
