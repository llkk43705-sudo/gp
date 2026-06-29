from __future__ import annotations

import re
from pathlib import Path

from openpyxl import Workbook

from ths_research_runner.models import ResearchPage, StockRecord, StockRunResult


PAGE_FILENAMES: dict[ResearchPage, str] = {
    ResearchPage.HOME: "01_home.png",
    ResearchPage.KLINE: "02_kline.png",
    ResearchPage.F10: "03_f10.png",
    ResearchPage.FINANCE: "04_finance.png",
}


def safe_stock_folder_name(stock: StockRecord) -> str:
    suffix = f"_{stock.name}" if stock.name else ""
    raw_name = f"{stock.code}{suffix}"
    folder_name = re.sub(r"[\x00-\x1f/:\\]+", "_", raw_name).strip("_")
    if folder_name in {"", ".", ".."}:
        return "stock"
    return folder_name


class ArtifactWriter:
    def __init__(self, run_dir: Path):
        self.run_dir = Path(run_dir)

    def screenshot_path(self, stock: StockRecord, page: ResearchPage) -> Path:
        return self.run_dir / safe_stock_folder_name(stock) / PAGE_FILENAMES[page]

    def ensure_stock_dir(self, stock: StockRecord) -> Path:
        folder = self.run_dir / safe_stock_folder_name(stock)
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def write_summary(self, results: list[StockRunResult]) -> Path:
        self.run_dir.mkdir(parents=True, exist_ok=True)
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "summary"
        headers = [
            "code",
            "name",
            "note",
            "status",
            "home_screenshot",
            "kline_screenshot",
            "f10_screenshot",
            "finance_screenshot",
            "failure_reason",
            "started_at",
            "finished_at",
        ]
        sheet.append(headers)
        for result in results:
            sheet.append(
                [
                    result.stock.code,
                    result.stock.name,
                    result.stock.note,
                    result.status.value,
                    _path_text(result.screenshots.get(ResearchPage.HOME)),
                    _path_text(result.screenshots.get(ResearchPage.KLINE)),
                    _path_text(result.screenshots.get(ResearchPage.F10)),
                    _path_text(result.screenshots.get(ResearchPage.FINANCE)),
                    result.failure_reason,
                    result.started_at.isoformat(timespec="seconds"),
                    result.finished_at.isoformat(timespec="seconds") if result.finished_at else "",
                ]
            )
        summary_path = self.run_dir / "summary.xlsx"
        workbook.save(summary_path)
        return summary_path


def _path_text(path: Path | None) -> str:
    return str(path) if path else ""
