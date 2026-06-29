from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
from openpyxl import load_workbook
from openpyxl.cell.cell import Cell

from ths_research_runner.models import StockRecord


class InputValidationError(ValueError):
    pass


def load_stock_records(path: Path) -> list[StockRecord]:
    path = Path(path)
    if path.suffix.lower() == ".csv":
        frame = pd.read_csv(path, dtype=str, keep_default_na=False)
        frame.columns = [str(column).strip() for column in frame.columns]
        columns = list(frame.columns)
        rows = [(index + 2, row) for index, row in frame.iterrows()]
    elif path.suffix.lower() in {".xlsx", ".xlsm"}:
        columns, rows = _load_excel_rows(path)
    else:
        raise InputValidationError(f"unsupported input file type: {path.suffix}")

    if "code" not in columns:
        raise InputValidationError("missing required column: code")

    records: list[StockRecord] = []
    for row_number, row in rows:
        code = row.get("code", "").strip()
        if not code:
            raise InputValidationError(f"row {row_number} has blank code")
        records.append(
            StockRecord(
                code=code,
                name=row.get("name", "").strip(),
                note=row.get("note", "").strip(),
            )
        )
    return records


def _load_excel_rows(path: Path) -> tuple[list[str], list[tuple[int, dict[str, str]]]]:
    workbook = load_workbook(path, data_only=True, read_only=False)
    sheet = workbook.active
    rows = list(sheet.iter_rows())
    if not rows:
        return [], []

    columns = [_cell_text(cell).strip() for cell in rows[0]]
    records: list[tuple[int, dict[str, str]]] = []
    for row_number, cells in enumerate(rows[1:], start=2):
        row = {
            column: _excel_cell_text(cell, column)
            for column, cell in zip(columns, cells)
            if column
        }
        records.append((row_number, row))
    return columns, records


def _excel_cell_text(cell: Cell, column: str) -> str:
    if column == "code" and _is_all_zero_format(cell.number_format):
        value = cell.value
        if isinstance(value, int):
            return f"{value:0{len(cell.number_format)}d}"
        if isinstance(value, float) and value.is_integer():
            return f"{int(value):0{len(cell.number_format)}d}"
    return _cell_text(cell).strip()


def _is_all_zero_format(number_format: str) -> bool:
    return bool(number_format) and set(number_format) == {"0"}


def _cell_text(cell: Cell) -> str:
    value: Any = cell.value
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)
