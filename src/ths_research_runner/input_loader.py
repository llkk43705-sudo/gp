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
