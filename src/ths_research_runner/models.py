from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from pathlib import Path


class ResearchPage(StrEnum):
    HOME = "home"
    KLINE = "kline"
    F10 = "f10"
    FINANCE = "finance"


PAGE_SEQUENCE: tuple[ResearchPage, ...] = (
    ResearchPage.HOME,
    ResearchPage.KLINE,
    ResearchPage.F10,
    ResearchPage.FINANCE,
)


class StockStatus(StrEnum):
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"


@dataclass(frozen=True)
class StockRecord:
    code: str
    name: str = ""
    note: str = ""


@dataclass
class StockRunResult:
    stock: StockRecord
    started_at: datetime
    finished_at: datetime | None = None
    screenshots: dict[ResearchPage, Path] = field(default_factory=dict)
    failure_reason: str = ""

    @property
    def status(self) -> StockStatus:
        if set(PAGE_SEQUENCE).issubset(self.screenshots):
            return StockStatus.SUCCESS
        if self.screenshots:
            return StockStatus.PARTIAL
        return StockStatus.FAILED
