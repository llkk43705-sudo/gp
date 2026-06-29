from pathlib import Path

import pytest

from ths_research_runner.controller import FakeTonghuashunController, MacTonghuashunController
from ths_research_runner.models import ResearchPage, StockRecord
from ths_research_runner.safety import SafetyViolation


def test_fake_controller_creates_screenshot_file(tmp_path: Path):
    controller = FakeTonghuashunController()
    target = tmp_path / "01_home.png"

    controller.open_stock(StockRecord(code="600519"))
    controller.capture_page(ResearchPage.HOME, target)

    assert target.exists()
    assert target.read_bytes().startswith(b"\x89PNG")


def test_fake_controller_can_fail_specific_page(tmp_path: Path):
    controller = FakeTonghuashunController(fail_pages={ResearchPage.FINANCE: "finance page not found"})
    controller.open_stock(StockRecord(code="600519"))

    with pytest.raises(RuntimeError, match="finance page not found"):
        controller.capture_page(ResearchPage.FINANCE, tmp_path / "04_finance.png")


def test_mac_controller_rejects_trading_target_before_clicking():
    controller = MacTonghuashunController(app_path="/Applications/同花顺.app")

    with pytest.raises(SafetyViolation):
        controller.assert_safe_target("买入")
