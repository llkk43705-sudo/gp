from pathlib import Path

from openpyxl import load_workbook

from ths_research_runner.artifacts import ArtifactWriter
from ths_research_runner.controller import FakeTonghuashunController
from ths_research_runner.models import PAGE_SEQUENCE, ResearchPage, StockRecord, StockStatus
from ths_research_runner.runner import run_batch
from ths_research_runner.safety import SafetyViolation


def test_run_batch_captures_all_pages_and_summary(tmp_path: Path):
    results = run_batch(
        stocks=[StockRecord(code="600519", name="Moutai")],
        output_dir=tmp_path,
        controller=FakeTonghuashunController(),
    )

    assert results[0].status == StockStatus.SUCCESS
    assert set(results[0].screenshots) == set(PAGE_SEQUENCE)
    for screenshot in results[0].screenshots.values():
        assert screenshot.exists()

    summary = tmp_path / "summary.xlsx"
    assert summary.exists()
    workbook = load_workbook(summary)
    sheet = workbook.active
    assert sheet["A2"].value == "600519"
    assert sheet["B2"].value == "Moutai"
    assert sheet["D2"].value == "success"


def test_run_batch_marks_partial_and_continues(tmp_path: Path):
    controller = FailFinanceForFirstStockController(
        fail_pages={ResearchPage.FINANCE: "finance page not found"}
    )

    results = run_batch(
        stocks=[StockRecord(code="600519"), StockRecord(code="000001")],
        output_dir=tmp_path,
        controller=controller,
    )

    assert results[0].status == StockStatus.PARTIAL
    assert results[0].failure_reason == "finance page not found"
    assert (tmp_path / "600519" / "03_f10.png").exists()
    assert results[1].status == StockStatus.SUCCESS
    assert (tmp_path / "000001" / "04_finance.png").exists()


def test_run_batch_captures_setup_failure_and_continues(tmp_path: Path, monkeypatch):
    original_ensure_stock_dir = ArtifactWriter.ensure_stock_dir

    def fail_for_first_stock(self, stock: StockRecord):
        if stock.code == "600519":
            raise RuntimeError("cannot create stock folder")
        return original_ensure_stock_dir(self, stock)

    monkeypatch.setattr(ArtifactWriter, "ensure_stock_dir", fail_for_first_stock)

    results = run_batch(
        stocks=[StockRecord(code="600519"), StockRecord(code="000001")],
        output_dir=tmp_path,
        controller=FakeTonghuashunController(),
    )

    assert results[0].status == StockStatus.FAILED
    assert results[0].failure_reason == "cannot create stock folder"
    assert results[0].finished_at is not None
    assert results[1].status == StockStatus.SUCCESS
    assert (tmp_path / "000001" / "04_finance.png").exists()
    assert (tmp_path / "summary.xlsx").exists()


def test_run_batch_stops_after_safety_violation_and_writes_summary(tmp_path: Path):
    controller = SafetyViolationOnFirstStockController()

    results = run_batch(
        stocks=[StockRecord(code="600519"), StockRecord(code="000001")],
        output_dir=tmp_path,
        controller=controller,
    )

    assert controller.opened_codes == ["600519"]
    assert len(results) == 1
    assert results[0].status == StockStatus.FAILED
    assert "forbidden trading-related UI target" in results[0].failure_reason
    assert results[0].finished_at is not None

    summary = tmp_path / "summary.xlsx"
    assert summary.exists()
    workbook = load_workbook(summary)
    sheet = workbook.active
    assert sheet["A2"].value == "600519"
    assert sheet["D2"].value == "failed"
    assert sheet["A3"].value is None


def test_run_batch_retries_page_capture_once(tmp_path: Path):
    controller = FailPageOnceController(ResearchPage.HOME)

    results = run_batch(
        stocks=[StockRecord(code="600519")],
        output_dir=tmp_path,
        controller=controller,
    )

    assert results[0].status == StockStatus.SUCCESS
    assert controller.capture_attempts[ResearchPage.HOME] == 2
    assert (tmp_path / "600519" / "01_home.png").exists()


class FailFinanceForFirstStockController(FakeTonghuashunController):
    def capture_page(self, page: ResearchPage, output_path: Path) -> None:
        if self.current_stock and self.current_stock.code == "600519":
            return super().capture_page(page, output_path)

        fail_pages = self.fail_pages
        self.fail_pages = {}
        try:
            return super().capture_page(page, output_path)
        finally:
            self.fail_pages = fail_pages


class SafetyViolationOnFirstStockController(FakeTonghuashunController):
    def __init__(self):
        super().__init__()
        self.opened_codes: list[str] = []

    def open_stock(self, stock: StockRecord) -> None:
        self.opened_codes.append(stock.code)
        super().open_stock(stock)

    def capture_page(self, page: ResearchPage, output_path: Path) -> None:
        raise SafetyViolation("forbidden trading-related UI target: buy")


class FailPageOnceController(FakeTonghuashunController):
    def __init__(self, page_to_fail: ResearchPage):
        super().__init__()
        self.page_to_fail = page_to_fail
        self.capture_attempts: dict[ResearchPage, int] = {}

    def capture_page(self, page: ResearchPage, output_path: Path) -> None:
        self.capture_attempts[page] = self.capture_attempts.get(page, 0) + 1
        if page == self.page_to_fail and self.capture_attempts[page] == 1:
            raise RuntimeError("temporary screenshot failure")
        super().capture_page(page, output_path)
