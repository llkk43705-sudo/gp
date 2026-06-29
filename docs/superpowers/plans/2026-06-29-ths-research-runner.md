# THS Research Runner Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local Python CLI that reads an Excel or CSV stock list, drives the installed Tonghuashun desktop client for non-trading research pages, captures screenshots, and writes a summary workbook.

**Architecture:** The first layer is a fully tested data and artifact pipeline with a fake controller, so batch behavior is reliable before desktop automation is added. The second layer adds a macOS Tonghuashun controller behind the same interface, with calibration and safety checks centralized before any click or navigation action.

**Tech Stack:** Python 3.11+, pytest, pandas, openpyxl, Pillow, stdlib argparse/dataclasses/json/pathlib/subprocess.

---

## File Structure

- Create: `pyproject.toml` for package metadata, console script, and test configuration.
- Create: `README.md` with setup, calibration, run examples, and safety boundaries.
- Create: `src/ths_research_runner/__init__.py` with package version.
- Create: `src/ths_research_runner/models.py` for shared dataclasses and page constants.
- Create: `src/ths_research_runner/input_loader.py` for `.xlsx` and `.csv` parsing.
- Create: `src/ths_research_runner/artifacts.py` for output directory, stock folder, screenshot paths, and summary workbook writing.
- Create: `src/ths_research_runner/safety.py` for forbidden UI target checks.
- Create: `src/ths_research_runner/controller.py` for controller protocol, fake controller, and macOS controller shell.
- Create: `src/ths_research_runner/calibration.py` for local config load/save.
- Create: `src/ths_research_runner/runner.py` for batch orchestration.
- Create: `src/ths_research_runner/cli.py` for command parsing.
- Create: `tests/` test files matching each focused module.

## Task 1: Project Scaffold

**Files:**
- Create: `pyproject.toml`
- Create: `README.md`
- Create: `src/ths_research_runner/__init__.py`
- Create: `src/ths_research_runner/models.py`
- Create: `tests/test_models.py`

- [ ] **Step 1: Write the package metadata**

Create `pyproject.toml`:

```toml
[build-system]
requires = ["setuptools>=69", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "ths-research-runner"
version = "0.1.0"
description = "Batch non-trading research screenshot runner for Tonghuashun desktop."
requires-python = ">=3.11"
dependencies = [
  "openpyxl>=3.1.5",
  "pandas>=2.2.2",
  "Pillow>=10.4.0",
]

[project.optional-dependencies]
dev = ["pytest>=8.2.0"]

[project.scripts]
ths-research-runner = "ths_research_runner.cli:main"

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
```

- [ ] **Step 2: Create package and model files**

Create `src/ths_research_runner/__init__.py`:

```python
__version__ = "0.1.0"
```

Create `src/ths_research_runner/models.py`:

```python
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
        if len(self.screenshots) == len(PAGE_SEQUENCE):
            return StockStatus.SUCCESS
        if self.screenshots:
            return StockStatus.PARTIAL
        return StockStatus.FAILED
```

- [ ] **Step 3: Add the first model test**

Create `tests/test_models.py`:

```python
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


def test_stock_result_status_failed_when_no_pages_exist():
    result = StockRunResult(
        stock=StockRecord(code="600519"),
        started_at=datetime(2026, 6, 29, 10, 0),
    )

    assert result.status == StockStatus.FAILED
```

- [ ] **Step 4: Run the scaffold tests**

Run:

```bash
python -m pytest tests/test_models.py -v
```

Expected: `3 passed`.

- [ ] **Step 5: Add initial README**

Create `README.md`:

```markdown
# THS Research Runner

Local batch research assistant for the macOS Tonghuashun desktop client.

This tool reads an Excel or CSV stock list, opens non-trading research pages in
Tonghuashun, captures screenshots, and writes a summary workbook.

Safety boundary: this project does not automate buy, sell, cancel, submit,
confirm, order, or trade actions.

## Planned commands

```bash
ths-research-runner calibrate
ths-research-runner run --input stocks.xlsx
```
```

- [ ] **Step 6: Commit**

```bash
git add pyproject.toml README.md src/ths_research_runner/__init__.py src/ths_research_runner/models.py tests/test_models.py
git commit -m "chore: scaffold THS research runner"
```

## Task 2: Input Loader

**Files:**
- Create: `src/ths_research_runner/input_loader.py`
- Create: `tests/test_input_loader.py`

- [ ] **Step 1: Write failing input loader tests**

Create `tests/test_input_loader.py`:

```python
from pathlib import Path

import pandas as pd
import pytest

from ths_research_runner.input_loader import InputValidationError, load_stock_records
from ths_research_runner.models import StockRecord


def test_load_csv_requires_code_column(tmp_path: Path):
    path = tmp_path / "stocks.csv"
    path.write_text("name\nPing An Bank\n", encoding="utf-8")

    with pytest.raises(InputValidationError, match="missing required column: code"):
        load_stock_records(path)


def test_load_csv_normalizes_code_name_and_note(tmp_path: Path):
    path = tmp_path / "stocks.csv"
    path.write_text("code,name,note\n000001,Ping An Bank,watch\n", encoding="utf-8")

    assert load_stock_records(path) == [
        StockRecord(code="000001", name="Ping An Bank", note="watch")
    ]


def test_load_xlsx_preserves_leading_zero_code(tmp_path: Path):
    path = tmp_path / "stocks.xlsx"
    pd.DataFrame([{"code": "000001", "name": "Ping An Bank"}]).to_excel(path, index=False)

    assert load_stock_records(path) == [
        StockRecord(code="000001", name="Ping An Bank", note="")
    ]


def test_load_rejects_blank_code_rows(tmp_path: Path):
    path = tmp_path / "stocks.csv"
    path.write_text("code,name\n,Blank\n", encoding="utf-8")

    with pytest.raises(InputValidationError, match="row 2 has blank code"):
        load_stock_records(path)


def test_load_rejects_unsupported_file_type(tmp_path: Path):
    path = tmp_path / "stocks.txt"
    path.write_text("code\n600519\n", encoding="utf-8")

    with pytest.raises(InputValidationError, match="unsupported input file type"):
        load_stock_records(path)
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```bash
python -m pytest tests/test_input_loader.py -v
```

Expected: import failure because `ths_research_runner.input_loader` does not exist.

- [ ] **Step 3: Implement input loader**

Create `src/ths_research_runner/input_loader.py`:

```python
from __future__ import annotations

from pathlib import Path

import pandas as pd

from ths_research_runner.models import StockRecord


class InputValidationError(ValueError):
    pass


def load_stock_records(path: Path) -> list[StockRecord]:
    path = Path(path)
    if path.suffix.lower() == ".csv":
        frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    elif path.suffix.lower() in {".xlsx", ".xlsm"}:
        frame = pd.read_excel(path, dtype=str, keep_default_na=False)
    else:
        raise InputValidationError(f"unsupported input file type: {path.suffix}")

    frame.columns = [str(column).strip() for column in frame.columns]
    if "code" not in frame.columns:
        raise InputValidationError("missing required column: code")

    records: list[StockRecord] = []
    for index, row in frame.iterrows():
        row_number = index + 2
        code = str(row.get("code", "")).strip()
        if not code:
            raise InputValidationError(f"row {row_number} has blank code")
        records.append(
            StockRecord(
                code=code,
                name=str(row.get("name", "")).strip(),
                note=str(row.get("note", "")).strip(),
            )
        )
    return records
```

- [ ] **Step 4: Run input loader tests**

Run:

```bash
python -m pytest tests/test_input_loader.py -v
```

Expected: `5 passed`.

- [ ] **Step 5: Commit**

```bash
git add src/ths_research_runner/input_loader.py tests/test_input_loader.py
git commit -m "feat: load stock input files"
```

## Task 3: Artifact and Summary Writer

**Files:**
- Create: `src/ths_research_runner/artifacts.py`
- Create: `tests/test_artifacts.py`

- [ ] **Step 1: Write failing artifact tests**

Create `tests/test_artifacts.py`:

```python
from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook

from ths_research_runner.artifacts import ArtifactWriter, safe_stock_folder_name
from ths_research_runner.models import ResearchPage, StockRecord, StockRunResult


def test_safe_stock_folder_name_uses_code_and_name():
    assert safe_stock_folder_name(StockRecord(code="600519", name="Kweichow/Moutai")) == "600519_Kweichow_Moutai"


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
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```bash
python -m pytest tests/test_artifacts.py -v
```

Expected: import failure because `ths_research_runner.artifacts` does not exist.

- [ ] **Step 3: Implement artifact writer**

Create `src/ths_research_runner/artifacts.py`:

```python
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
    return re.sub(r"[^0-9A-Za-z._-]+", "_", raw_name).strip("_")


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
```

- [ ] **Step 4: Run artifact tests**

Run:

```bash
python -m pytest tests/test_artifacts.py -v
```

Expected: `3 passed`.

- [ ] **Step 5: Commit**

```bash
git add src/ths_research_runner/artifacts.py tests/test_artifacts.py
git commit -m "feat: write research artifacts"
```

## Task 4: Safety Checks

**Files:**
- Create: `src/ths_research_runner/safety.py`
- Create: `tests/test_safety.py`

- [ ] **Step 1: Write failing safety tests**

Create `tests/test_safety.py`:

```python
import pytest

from ths_research_runner.safety import SafetyViolation, assert_safe_ui_target, is_forbidden_ui_target


def test_forbidden_targets_include_trading_words_in_english_and_chinese():
    assert is_forbidden_ui_target("buy button")
    assert is_forbidden_ui_target("sell order")
    assert is_forbidden_ui_target("撤单")
    assert is_forbidden_ui_target("买入")
    assert is_forbidden_ui_target("卖出")
    assert is_forbidden_ui_target("委托确认")


def test_research_targets_are_allowed():
    assert not is_forbidden_ui_target("F10 company profile")
    assert not is_forbidden_ui_target("finance page")
    assert not is_forbidden_ui_target("K-line")


def test_assert_safe_ui_target_raises_clear_error():
    with pytest.raises(SafetyViolation, match="forbidden trading-related UI target"):
        assert_safe_ui_target("confirm order")
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```bash
python -m pytest tests/test_safety.py -v
```

Expected: import failure because `ths_research_runner.safety` does not exist.

- [ ] **Step 3: Implement safety checks**

Create `src/ths_research_runner/safety.py`:

```python
from __future__ import annotations


FORBIDDEN_TERMS = (
    "buy",
    "sell",
    "cancel",
    "submit",
    "confirm",
    "order",
    "trade",
    "买入",
    "卖出",
    "撤单",
    "下单",
    "委托",
    "成交",
    "交易",
    "确认",
)


class SafetyViolation(RuntimeError):
    pass


def is_forbidden_ui_target(label: str) -> bool:
    normalized = label.casefold()
    return any(term.casefold() in normalized for term in FORBIDDEN_TERMS)


def assert_safe_ui_target(label: str) -> None:
    if is_forbidden_ui_target(label):
        raise SafetyViolation(f"forbidden trading-related UI target: {label}")
```

- [ ] **Step 4: Run safety tests**

Run:

```bash
python -m pytest tests/test_safety.py -v
```

Expected: `3 passed`.

- [ ] **Step 5: Commit**

```bash
git add src/ths_research_runner/safety.py tests/test_safety.py
git commit -m "feat: add automation safety checks"
```

## Task 5: Calibration Store

**Files:**
- Create: `src/ths_research_runner/calibration.py`
- Create: `tests/test_calibration.py`

- [ ] **Step 1: Write failing calibration tests**

Create `tests/test_calibration.py`:

```python
from pathlib import Path

from ths_research_runner.calibration import CalibrationConfig, load_calibration, save_calibration


def test_load_missing_calibration_returns_default(tmp_path: Path):
    config = load_calibration(tmp_path / "config.json")

    assert config.search_box == [0, 0]
    assert config.screenshot_region == [0, 0, 0, 0]


def test_save_and_load_calibration(tmp_path: Path):
    path = tmp_path / "config.json"
    config = CalibrationConfig(
        search_box=[100, 200],
        screenshot_region=[10, 20, 800, 600],
        page_targets={"home": [1, 2], "finance": [3, 4]},
    )

    save_calibration(path, config)

    assert load_calibration(path) == config
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```bash
python -m pytest tests/test_calibration.py -v
```

Expected: import failure because `ths_research_runner.calibration` does not exist.

- [ ] **Step 3: Implement calibration store**

Create `src/ths_research_runner/calibration.py`:

```python
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class CalibrationConfig:
    search_box: list[int] = field(default_factory=lambda: [0, 0])
    screenshot_region: list[int] = field(default_factory=lambda: [0, 0, 0, 0])
    page_targets: dict[str, list[int]] = field(default_factory=dict)


def load_calibration(path: Path) -> CalibrationConfig:
    path = Path(path)
    if not path.exists():
        return CalibrationConfig()
    data = json.loads(path.read_text(encoding="utf-8"))
    return CalibrationConfig(
        search_box=list(data.get("search_box", [0, 0])),
        screenshot_region=list(data.get("screenshot_region", [0, 0, 0, 0])),
        page_targets={key: list(value) for key, value in data.get("page_targets", {}).items()},
    )


def save_calibration(path: Path, config: CalibrationConfig) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(config), indent=2), encoding="utf-8")
```

- [ ] **Step 4: Run calibration tests**

Run:

```bash
python -m pytest tests/test_calibration.py -v
```

Expected: `2 passed`.

- [ ] **Step 5: Commit**

```bash
git add src/ths_research_runner/calibration.py tests/test_calibration.py
git commit -m "feat: store UI calibration"
```

## Task 6: Controller Interface and Fake Controller

**Files:**
- Create: `src/ths_research_runner/controller.py`
- Create: `tests/test_controller.py`

- [ ] **Step 1: Write failing controller tests**

Create `tests/test_controller.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```bash
python -m pytest tests/test_controller.py -v
```

Expected: import failure because `ths_research_runner.controller` does not exist.

- [ ] **Step 3: Implement controller interface and fake controller**

Create `src/ths_research_runner/controller.py`:

```python
from __future__ import annotations

from pathlib import Path
from typing import Protocol

from PIL import Image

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
    def __init__(self, app_path: str = "/Applications/同花顺.app"):
        self.app_path = Path(app_path)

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
```

- [ ] **Step 4: Run controller tests**

Run:

```bash
python -m pytest tests/test_controller.py -v
```

Expected: `3 passed`.

- [ ] **Step 5: Commit**

```bash
git add src/ths_research_runner/controller.py tests/test_controller.py
git commit -m "feat: define Tonghuashun controller interface"
```

## Task 7: Batch Runner

**Files:**
- Create: `src/ths_research_runner/runner.py`
- Create: `tests/test_runner.py`

- [ ] **Step 1: Write failing runner tests**

Create `tests/test_runner.py`:

```python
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
    controller = FakeTonghuashunController(
        fail_pages={ResearchPage.FINANCE: "finance page not found"}
    )

    results = run_batch(
        stocks=[StockRecord(code="600519"), StockRecord(code="000001")],
        output_dir=tmp_path,
        controller=controller,
    )

    assert results[0].status == StockStatus.PARTIAL
    assert results[0].failure_reason == "finance page not found"
    assert results[1].status == StockStatus.PARTIAL
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```bash
python -m pytest tests/test_runner.py -v
```

Expected: import failure because `ths_research_runner.runner` does not exist.

- [ ] **Step 3: Implement batch runner**

Create `src/ths_research_runner/runner.py`:

```python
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
        writer.ensure_stock_dir(stock)
        try:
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
```

- [ ] **Step 4: Run runner tests**

Run:

```bash
python -m pytest tests/test_runner.py -v
```

Expected: `2 passed`.

- [ ] **Step 5: Run all tests**

Run:

```bash
python -m pytest -v
```

Expected: all tests pass.

- [ ] **Step 6: Commit**

```bash
git add src/ths_research_runner/runner.py tests/test_runner.py
git commit -m "feat: run batch screenshot workflow"
```

## Task 8: CLI Commands

**Files:**
- Create: `src/ths_research_runner/cli.py`
- Create: `tests/test_cli.py`
- Modify: `README.md`

- [ ] **Step 1: Write failing CLI tests**

Create `tests/test_cli.py`:

```python
from pathlib import Path

from ths_research_runner.cli import main


def test_cli_run_with_fake_controller(tmp_path: Path):
    input_path = tmp_path / "stocks.csv"
    output_dir = tmp_path / "out"
    input_path.write_text("code,name\n600519,Moutai\n", encoding="utf-8")

    exit_code = main(["run", "--input", str(input_path), "--output", str(output_dir), "--controller", "fake"])

    assert exit_code == 0
    assert (output_dir / "summary.xlsx").exists()
    assert (output_dir / "600519_Moutai" / "01_home.png").exists()


def test_cli_calibrate_writes_default_config(tmp_path: Path):
    config_path = tmp_path / "config.json"

    exit_code = main(["calibrate", "--config", str(config_path)])

    assert exit_code == 0
    assert config_path.exists()


def test_cli_run_accepts_config_path_with_fake_controller(tmp_path: Path):
    input_path = tmp_path / "stocks.csv"
    output_dir = tmp_path / "out"
    config_path = tmp_path / "config.json"
    input_path.write_text("code,name\n000001,Ping An Bank\n", encoding="utf-8")

    exit_code = main(
        [
            "run",
            "--input",
            str(input_path),
            "--output",
            str(output_dir),
            "--config",
            str(config_path),
            "--controller",
            "fake",
        ]
    )

    assert exit_code == 0
    assert (output_dir / "summary.xlsx").exists()
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```bash
python -m pytest tests/test_cli.py -v
```

Expected: import failure because `ths_research_runner.cli` does not exist.

- [ ] **Step 3: Implement CLI**

Create `src/ths_research_runner/cli.py`:

```python
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from ths_research_runner.calibration import CalibrationConfig, load_calibration, save_calibration
from ths_research_runner.controller import FakeTonghuashunController, MacTonghuashunController
from ths_research_runner.input_loader import load_stock_records
from ths_research_runner.runner import run_batch


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ths-research-runner")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--input", required=True, type=Path)
    run_parser.add_argument("--output", type=Path)
    run_parser.add_argument("--config", type=Path, default=Path(".ths_research_runner/config.json"))
    run_parser.add_argument("--controller", choices=["mac", "fake"], default="mac")

    calibrate_parser = subparsers.add_parser("calibrate")
    calibrate_parser.add_argument("--config", type=Path, default=Path(".ths_research_runner/config.json"))

    args = parser.parse_args(argv)
    if args.command == "calibrate":
        save_calibration(args.config, CalibrationConfig())
        print(f"Calibration config written to {args.config}")
        return 0

    stocks = load_stock_records(args.input)
    output_dir = args.output or Path("outputs") / datetime.now().strftime("%Y-%m-%d_%H%M")
    calibration = load_calibration(args.config)
    controller = (
        FakeTonghuashunController()
        if args.controller == "fake"
        else MacTonghuashunController(calibration=calibration)
    )
    results = run_batch(stocks=stocks, output_dir=output_dir, controller=controller)
    print(f"Processed {len(results)} stocks. Summary: {output_dir / 'summary.xlsx'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Update README with runnable commands**

Modify `README.md` to:

```markdown
# THS Research Runner

Local batch research assistant for the macOS Tonghuashun desktop client.

This tool reads an Excel or CSV stock list, opens non-trading research pages in
Tonghuashun, captures screenshots, and writes a summary workbook.

Safety boundary: this project does not automate buy, sell, cancel, submit,
confirm, order, or trade actions.

## Install for development

```bash
python -m pip install -e ".[dev]"
```

## Input file

Required column: `code`

Optional columns: `name`, `note`

```csv
code,name,note
600519,Moutai,watch
000001,Ping An Bank,banking benchmark
```

## Run with the fake controller

```bash
ths-research-runner run --input stocks.csv --output outputs/demo --controller fake
```

## Create calibration file

```bash
ths-research-runner calibrate
```

## Run with the macOS controller

```bash
ths-research-runner run --input stocks.csv --config .ths_research_runner/config.json
```

The macOS controller uses `.ths_research_runner/config.json` unless another
config path is passed with `--config`.
Do not store broker credentials or account secrets in this project.
```

- [ ] **Step 5: Run CLI tests and all tests**

Run:

```bash
python -m pytest tests/test_cli.py -v
python -m pytest -v
```

Expected: all tests pass.

- [ ] **Step 6: Commit**

```bash
git add src/ths_research_runner/cli.py tests/test_cli.py README.md
git commit -m "feat: add research runner CLI"
```

## Task 9: macOS Controller First Pass

**Files:**
- Modify: `src/ths_research_runner/controller.py`
- Create: `tests/test_mac_controller.py`
- Modify: `README.md`

- [ ] **Step 1: Write macOS controller unit tests for calibrated automation**

Create `tests/test_mac_controller.py`:

```python
from pathlib import Path

import pytest

from ths_research_runner.calibration import CalibrationConfig
from ths_research_runner.controller import MacTonghuashunController
from ths_research_runner.models import ResearchPage
from ths_research_runner.models import StockRecord


class RecordingCommandRunner:
    def __init__(self):
        self.commands: list[list[str]] = []

    def run(self, command: list[str]) -> None:
        self.commands.append(command)


def test_mac_controller_reports_missing_app(tmp_path: Path):
    controller = MacTonghuashunController(
        app_path=str(tmp_path / "Missing.app"),
        command_runner=RecordingCommandRunner(),
    )

    with pytest.raises(FileNotFoundError, match="Tonghuashun app not found"):
        controller.launch_or_focus()


def test_mac_controller_launches_existing_app(tmp_path: Path):
    app = tmp_path / "同花顺.app"
    app.mkdir()
    runner = RecordingCommandRunner()
    controller = MacTonghuashunController(app_path=str(app), command_runner=runner)

    controller.launch_or_focus()

    assert runner.commands == [["open", "-a", str(app)]]


def test_mac_controller_opens_stock_with_calibrated_search_box(tmp_path: Path):
    app = tmp_path / "同花顺.app"
    app.mkdir()
    runner = RecordingCommandRunner()
    controller = MacTonghuashunController(
        app_path=str(app),
        calibration=CalibrationConfig(search_box=[100, 200]),
        command_runner=runner,
    )

    controller.open_stock(StockRecord(code="600519"))

    joined = "\n".join(" ".join(command) for command in runner.commands)
    assert "osascript" in joined
    assert "click at {100, 200}" in joined
    assert 'keystroke "600519"' in joined
    assert "key code 36" in joined


def test_mac_controller_captures_page_with_calibrated_target(tmp_path: Path):
    app = tmp_path / "同花顺.app"
    app.mkdir()
    runner = RecordingCommandRunner()
    output = tmp_path / "shot.png"
    controller = MacTonghuashunController(
        app_path=str(app),
        calibration=CalibrationConfig(
            screenshot_region=[10, 20, 800, 600],
            page_targets={"home": [300, 400]},
        ),
        command_runner=runner,
    )

    controller.capture_page(ResearchPage.HOME, output)

    assert runner.commands[0][0] == "osascript"
    assert "click at {300, 400}" in runner.commands[0][-1]
    assert runner.commands[1] == ["screencapture", "-R", "10,20,800,600", str(output)]


def test_mac_controller_rejects_unknown_page_target():
    controller = MacTonghuashunController(
        app_path="/Applications/同花顺.app",
        calibration=CalibrationConfig(page_targets={}),
        command_runner=RecordingCommandRunner(),
    )

    with pytest.raises(RuntimeError, match="missing calibrated page target"):
        controller.page_target(ResearchPage.HOME)
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```bash
python -m pytest tests/test_mac_controller.py -v
```

Expected: failures because the controller does not accept calibration and lacks helper methods.

- [ ] **Step 3: Implement calibrated macOS controller**

Modify `src/ths_research_runner/controller.py` to include the command runner and replace `MacTonghuashunController`:

```python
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
        x, y, width, height = self.calibration.screenshot_region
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
        self._click(self.page_target(page), label=page.value)
        self.command_runner.run(self.screencapture_command(output_path))

    def _click(self, point: list[int], label: str) -> None:
        self.assert_safe_target(label)
        if len(point) != 2 or point == [0, 0]:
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
```

Also add these imports at the top of `controller.py`:

```python
import subprocess

from ths_research_runner.calibration import CalibrationConfig
```

- [ ] **Step 4: Run macOS controller tests and all tests**

Run:

```bash
python -m pytest tests/test_mac_controller.py -v
python -m pytest -v
```

Expected: all tests pass.

- [ ] **Step 5: Update README with calibrated macOS usage**

Append to `README.md`:

```markdown
## macOS controller status

The macOS controller verifies `/Applications/同花顺.app`, launches or focuses it,
clicks the calibrated search box, enters a stock code, clicks calibrated research
page targets, and captures the calibrated screenshot region.

The controller only uses labels from the approved research page sequence and
passes every label through the safety checker before clicking.
```

- [ ] **Step 6: Commit**

```bash
git add src/ths_research_runner/controller.py tests/test_mac_controller.py README.md
git commit -m "feat: add calibrated macOS controller"
```

## Task 10: Verification Run

**Files:**
- No source file required unless verification exposes a bug.

- [ ] **Step 1: Install package in editable mode**

Run:

```bash
python -m pip install -e ".[dev]"
```

Expected: package installs and exposes `ths-research-runner`.

- [ ] **Step 2: Run full tests**

Run:

```bash
python -m pytest -v
```

Expected: all tests pass.

- [ ] **Step 3: Run a fake-controller smoke test**

Run:

```bash
printf "code,name,note\n600519,Moutai,watch\n000001,Ping An Bank,bank benchmark\n" > /tmp/ths_stocks.csv
ths-research-runner run --input /tmp/ths_stocks.csv --output /tmp/ths_demo --controller fake
```

Expected: command exits `0`, prints `Processed 2 stocks`, and creates `/tmp/ths_demo/summary.xlsx`.

- [ ] **Step 4: Inspect generated files**

Run:

```bash
find /tmp/ths_demo -maxdepth 2 -type f | sort
```

Expected output includes:

```text
/tmp/ths_demo/000001_Ping_An_Bank/01_home.png
/tmp/ths_demo/000001_Ping_An_Bank/02_kline.png
/tmp/ths_demo/000001_Ping_An_Bank/03_f10.png
/tmp/ths_demo/000001_Ping_An_Bank/04_finance.png
/tmp/ths_demo/600519_Moutai/01_home.png
/tmp/ths_demo/600519_Moutai/02_kline.png
/tmp/ths_demo/600519_Moutai/03_f10.png
/tmp/ths_demo/600519_Moutai/04_finance.png
/tmp/ths_demo/summary.xlsx
```

- [ ] **Step 5: Confirm Git state**

Run:

```bash
git status --short
```

Expected: no unstaged or uncommitted implementation changes.
