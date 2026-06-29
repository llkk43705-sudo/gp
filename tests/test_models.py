from datetime import datetime
from pathlib import Path

from ths_research_runner.models import ResearchPage, StockRecord, StockRunResult, StockStatus


def test_stock_result_status_success_when_all_pages_exist():
    result = StockRunResult(
        stock=StockRecord(code="600519", name="Kweichow Moutai"),
        started_at=datetime(2026, 6, 29, 10, 0),
        screenshots={
            ResearchPage.HOME: Path("01_home.png"),
            ResearchPage.KLINE: Path("02_kline.png"),
            ResearchPage.F10: Path("03_f10.png"),
            ResearchPage.FINANCE: Path("04_finance.png"),
        },
    )

    assert result.status == StockStatus.SUCCESS


def test_stock_result_status_partial_when_some_pages_exist():
    result = StockRunResult(
        stock=StockRecord(code="600519"),
        started_at=datetime(2026, 6, 29, 10, 0),
        screenshots={ResearchPage.HOME: Path("01_home.png")},
    )

    assert result.status == StockStatus.PARTIAL


def test_stock_result_status_partial_when_required_page_missing():
    result = StockRunResult(
        stock=StockRecord(code="600519"),
        started_at=datetime(2026, 6, 29, 10, 0),
        screenshots={
            ResearchPage.HOME: Path("01_home.png"),
            ResearchPage.KLINE: Path("02_kline.png"),
            ResearchPage.F10: Path("03_f10.png"),
            "extra": Path("extra.png"),
        },
    )

    assert result.status == StockStatus.PARTIAL


def test_stock_result_status_failed_when_no_pages_exist():
    result = StockRunResult(
        stock=StockRecord(code="600519"),
        started_at=datetime(2026, 6, 29, 10, 0),
    )

    assert result.status == StockStatus.FAILED
