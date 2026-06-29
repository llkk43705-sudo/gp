from __future__ import annotations

from datetime import datetime
from pathlib import Path

from ths_research_runner.artifacts import ArtifactWriter
from ths_research_runner.controller import TonghuashunController
from ths_research_runner.models import PAGE_SEQUENCE, ResearchPage, StockRecord, StockRunResult


def run_batch(
    stocks: list[StockRecord],
    output_dir: Path,
    controller: TonghuashunController,
) -> list[StockRunResult]:
    writer = ArtifactWriter(output_dir)
    results: list[StockRunResult] = []
    controller.launch_or_focus()

    for stock in stocks:
        result = StockRunResult(stock=stock, started_at=datetime.now())
        try:
            writer.ensure_stock_dir(stock)
            controller.open_stock(stock)
            for page in PAGE_SEQUENCE:
                _capture_page(controller, writer, result, page)
        except Exception as exc:
            result.failure_reason = str(exc)
        finally:
            result.finished_at = datetime.now()
            results.append(result)

    writer.write_summary(results)
    return results


def _capture_page(
    controller: TonghuashunController,
    writer: ArtifactWriter,
    result: StockRunResult,
    page: ResearchPage,
) -> None:
    output_path = writer.screenshot_path(result.stock, page)
    controller.capture_page(page, output_path)
    result.screenshots[page] = output_path
