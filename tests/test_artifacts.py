from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook

from ths_research_runner.artifacts import ArtifactWriter, safe_stock_folder_name
from ths_research_runner.models import ResearchPage, StockRecord, StockRunResult


def test_safe_stock_folder_name_uses_code_and_name():
    assert safe_stock_folder_name(StockRecord(code="600519", name="Kweichow/Moutai")) == "600519_Kweichow_Moutai"


def test_safe_stock_folder_name_preserves_unicode_stock_name():
    assert safe_stock_folder_name(StockRecord(code="600519", name="贵州茅台")) == "600519_贵州茅台"


def test_safe_stock_folder_name_guards_dot_segments():
    folder_name = safe_stock_folder_name(StockRecord(code=".."))

    assert folder_name not in {".", ".."}
    assert folder_name


def test_safe_stock_folder_name_guards_all_invalid_segments():
    folder_name = safe_stock_folder_name(StockRecord(code="///"))

    assert folder_name not in {".", ".."}
    assert folder_name


def test_screenshot_path_uses_stable_page_names(tmp_path: Path):
    writer = ArtifactWriter(tmp_path)
    path = writer.screenshot_path(StockRecord(code="600519", name="Moutai"), ResearchPage.F10)

    assert path == tmp_path / "600519_Moutai" / "03_f10.png"


def test_write_summary_workbook(tmp_path: Path):
    writer = ArtifactWriter(tmp_path)
    stock = StockRecord(code="600519", name="Moutai", note="watch")
    result = StockRunResult(
        stock=stock,
        started_at=datetime(2026, 6, 29, 10, 0),
        finished_at=datetime(2026, 6, 29, 10, 1),
        screenshots={ResearchPage.HOME: tmp_path / "600519_Moutai" / "01_home.png"},
        failure_reason="finance page not found",
    )

    summary = writer.write_summary([result])
    workbook = load_workbook(summary)
    sheet = workbook.active

    assert sheet["A1"].value == "code"
    assert sheet["A2"].value == "600519"
    assert sheet["D2"].value == "partial"
    assert sheet["E2"].value.endswith("01_home.png")
    assert sheet["I2"].value == "finance page not found"
