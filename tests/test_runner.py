from pathlib import Path

from ths_research_runner.controller import FakeTonghuashunController
from ths_research_runner.models import ResearchPage, StockRecord, StockStatus
from ths_research_runner.runner import run_batch


def test_run_batch_captures_all_pages_and_summary(tmp_path: Path):
    results = run_batch(
        stocks=[StockRecord(code="600519", name="Moutai")],
        output_dir=tmp_path,
        controller=FakeTonghuashunController(),
    )

    assert results[0].status == StockStatus.SUCCESS
    assert (tmp_path / "600519_Moutai" / "01_home.png").exists()
    assert (tmp_path / "summary.xlsx").exists()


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
