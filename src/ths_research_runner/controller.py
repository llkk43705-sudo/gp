from __future__ import annotations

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


class MacTonghuashunController:
    def __init__(self, app_path: str = "/Applications/同花顺.app", calibration: CalibrationConfig | None = None):
        self.app_path = Path(app_path)
        self.calibration = calibration or CalibrationConfig()

    def assert_safe_target(self, label: str) -> None:
        assert_safe_ui_target(label)

    def launch_or_focus(self) -> None:
        if not self.app_path.exists():
            raise FileNotFoundError(f"Tonghuashun app not found at {self.app_path}")
        raise RuntimeError("macOS controller is inactive until calibrated automation is added in Task 9")

    def open_stock(self, stock: StockRecord) -> None:
        raise RuntimeError("macOS controller is inactive until calibrated automation is added in Task 9")

    def capture_page(self, page: ResearchPage, output_path: Path) -> None:
        self.assert_safe_target(page.value)
        raise RuntimeError("macOS controller is inactive until calibrated automation is added in Task 9")
